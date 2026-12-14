"""Analyzer tests run the real anthropic SDK against a mocked HTTP transport."""
import json

import anthropic
import httpx2
import pytest

from app.analyzer import ClaudeFoodAnalyzer
from app.errors import ApiError


def message(content, stop_reason="end_turn"):
    return {
        "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-opus-5-5",
        "content": content, "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": 1, "output_tokens": 1},
    }


def text(obj):
    return [{"type": "text", "text": obj if isinstance(obj, str) else json.dumps(obj)}]


class Transport:
    """Records requests and replies with a fixed response or raises."""

    def __init__(self):
        self.requests = []
        self.reply = None

    def __call__(self, request):
        self.requests.append(request)
        if isinstance(self.reply, Exception):
            raise self.reply
        status, body = self.reply
        return httpx2.Response(status, json=body)

    @property
    def body(self):
        return json.loads(self.requests[-1].content)


@pytest.fixture
def transport():
    return Transport()


@pytest.fixture
def analyzer(settings, transport):
    client = anthropic.AsyncAnthropic(
        api_key="test-key", max_retries=0,
        http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(transport)),
    )
    return ClaudeFoodAnalyzer(settings, client)


async def code_of(analyzer) -> str:
    with pytest.raises(ApiError) as e:
        await analyzer.analyze(b"x")
    return e.value.code


async def test_returns_analysis_and_sends_image(analyzer, transport, sample):
    transport.reply = (200, message(text(sample.model_dump())))
    assert await analyzer.analyze(b"jpegbytes") == sample
    body = transport.body
    assert body["model"] == "claude-opus-5-5"
    assert body["output_config"]["effort"] == "medium"
    fmt = body["output_config"]["format"]
    assert fmt["type"] == "json_schema" and fmt["schema"]["additionalProperties"] is False
    assert set(fmt["schema"]["required"]) == set(sample.model_dump())
    assert body["fallbacks"] == "default"
    assert "server-side-fallback-2026-07-01" in transport.requests[-1].headers["anthropic-beta"]
    assert "thinking" not in body and "temperature" not in body
    img = body["messages"][0]["content"][0]
    assert img["type"] == "image" and img["source"]["media_type"] == "image/jpeg"
    assert img["source"]["data"] == "anBlZ2J5dGVz"  # base64("jpegbytes")


async def test_confidence_clamped(analyzer, transport, sample):
    transport.reply = (200, message(text({**sample.model_dump(), "confidence": 1.4})))
    assert (await analyzer.analyze(b"x")).confidence == 1.0
    transport.reply = (200, message(text({**sample.model_dump(), "confidence": -0.2})))
    assert (await analyzer.analyze(b"x")).confidence == 0.0


async def test_negative_values_clamped_to_zero(analyzer, transport, sample):
    bad = {**sample.model_dump(), "calories_kcal": -5, "protein_g": -1, "carbs_g": -2, "fat_g": -3, "portion_grams": -10}
    transport.reply = (200, message(text(bad)))
    r = await analyzer.analyze(b"x")
    assert (r.calories_kcal, r.protein_g, r.carbs_g, r.fat_g, r.portion_grams) == (0, 0, 0, 0, 0)


async def test_refusal_with_text_maps_to_ai_refused(analyzer, transport):
    transport.reply = (200, message(text("I can't help with that."), "refusal"))
    assert await code_of(analyzer) == "ai_refused"


async def test_refusal_empty_maps_to_ai_refused(analyzer, transport):
    transport.reply = (200, message([], "refusal"))
    assert await code_of(analyzer) == "ai_refused"


async def test_truncated_json_at_max_tokens_maps_to_ai_error(analyzer, transport):
    transport.reply = (200, message(text('{"is_food": true, "food_name_th": "ข้าว'), "max_tokens"))
    assert await code_of(analyzer) == "ai_error"


async def test_invalid_json_maps_to_ai_error(analyzer, transport):
    transport.reply = (200, message(text({"is_food": True})))
    assert await code_of(analyzer) == "ai_error"


async def test_timeout_maps_to_ai_timeout(analyzer, transport):
    transport.reply = httpx2.ReadTimeout("slow")
    assert await code_of(analyzer) == "ai_timeout"


async def test_auth_error_maps_to_not_configured(analyzer, transport):
    transport.reply = (401, {"type": "error", "error": {"type": "authentication_error", "message": "bad key"}})
    assert await code_of(analyzer) == "ai_not_configured"


async def test_missing_credentials_maps_to_not_configured(settings, transport, monkeypatch):
    for var in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("HOME", str(settings.db_path.parent))
    client = anthropic.AsyncAnthropic(
        max_retries=0, http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(transport))
    )
    assert await code_of(ClaudeFoodAnalyzer(settings, client)) == "ai_not_configured"


async def test_other_api_errors_map_to_ai_error(analyzer, transport):
    transport.reply = httpx2.ConnectError("down")
    assert await code_of(analyzer) == "ai_error"
    transport.reply = (529, {"type": "error", "error": {"type": "overloaded_error", "message": "busy"}})
    assert await code_of(analyzer) == "ai_error"
