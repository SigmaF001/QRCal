from types import SimpleNamespace
from unittest.mock import AsyncMock

import anthropic
import httpx
import pytest

from app.analyzer import ClaudeFoodAnalyzer
from app.errors import ApiError
from app.schemas import FoodAnalysis

REQ = httpx.Request("POST", "https://api.anthropic.com/v1/messages")


def ok(analysis):
    return SimpleNamespace(stop_reason="end_turn", parsed_output=analysis)


@pytest.fixture
def fake_client():
    return SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(parse=AsyncMock())))


@pytest.fixture
def analyzer(settings, fake_client):
    return ClaudeFoodAnalyzer(settings, fake_client)


async def test_returns_parsed_output_and_sends_image(analyzer, fake_client, sample):
    fake_client.beta.messages.parse.return_value = ok(sample)
    result = await analyzer.analyze(b"jpegbytes")
    assert result == sample
    kw = fake_client.beta.messages.parse.call_args.kwargs
    assert kw["model"] == "claude-opus-5-5" and kw["output_format"] is FoodAnalysis
    assert kw["output_config"] == {"effort": "medium"}
    assert kw["fallbacks"] == "default" and kw["betas"] == ["server-side-fallback-2026-07-01"]
    assert "thinking" not in kw and "temperature" not in kw
    img = kw["messages"][0]["content"][0]
    assert img["type"] == "image" and img["source"]["media_type"] == "image/jpeg"
    assert img["source"]["data"] == "anBlZ2J5dGVz"  # base64("jpegbytes")


async def test_confidence_clamped(analyzer, fake_client, sample):
    fake_client.beta.messages.parse.return_value = ok(sample.model_copy(update={"confidence": 1.4}))
    assert (await analyzer.analyze(b"x")).confidence == 1.0
    fake_client.beta.messages.parse.return_value = ok(sample.model_copy(update={"confidence": -0.2}))
    assert (await analyzer.analyze(b"x")).confidence == 0.0


async def test_negative_values_clamped_to_zero(analyzer, fake_client, sample):
    bad = sample.model_copy(update={"calories_kcal": -5, "protein_g": -1, "carbs_g": -2, "fat_g": -3, "portion_grams": -10})
    fake_client.beta.messages.parse.return_value = ok(bad)
    r = await analyzer.analyze(b"x")
    assert (r.calories_kcal, r.protein_g, r.carbs_g, r.fat_g, r.portion_grams) == (0, 0, 0, 0, 0)


async def _code(analyzer, fake_client, **mock) -> str:
    for k, v in mock.items():
        setattr(fake_client.beta.messages.parse, k, v)
    with pytest.raises(ApiError) as e:
        await analyzer.analyze(b"x")
    return e.value.code


async def test_refusal_maps_to_ai_refused(analyzer, fake_client):
    refusal = SimpleNamespace(stop_reason="refusal", parsed_output=None)
    assert await _code(analyzer, fake_client, return_value=refusal) == "ai_refused"


async def test_missing_parsed_output_maps_to_ai_error(analyzer, fake_client):
    truncated = SimpleNamespace(stop_reason="max_tokens", parsed_output=None)
    assert await _code(analyzer, fake_client, return_value=truncated) == "ai_error"


async def test_timeout_maps_to_ai_timeout(analyzer, fake_client):
    assert await _code(analyzer, fake_client, side_effect=anthropic.APITimeoutError(request=REQ)) == "ai_timeout"


async def test_auth_error_maps_to_not_configured(analyzer, fake_client):
    resp = httpx.Response(401, request=REQ)
    err = anthropic.AuthenticationError("bad key", response=resp, body=None)
    assert await _code(analyzer, fake_client, side_effect=err) == "ai_not_configured"


async def test_missing_credentials_maps_to_not_configured(analyzer, fake_client):
    err = TypeError("Could not resolve authentication method. Expected one of api_key, auth_token")
    assert await _code(analyzer, fake_client, side_effect=err) == "ai_not_configured"


async def test_other_api_error_maps_to_ai_error(analyzer, fake_client):
    assert await _code(analyzer, fake_client, side_effect=anthropic.APIConnectionError(request=REQ)) == "ai_error"
    resp = httpx.Response(500, request=REQ)
    err = anthropic.InternalServerError("boom", response=resp, body=None)
    assert await _code(analyzer, fake_client, side_effect=err) == "ai_error"
