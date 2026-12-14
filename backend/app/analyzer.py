"""Food recognition and nutrition estimation with Claude vision."""
from __future__ import annotations

import base64
from typing import Protocol

import anthropic
from pydantic import ValidationError

from .config import Settings
from .errors import ApiError
from .schemas import FoodAnalysis

SYSTEM_PROMPT = """\
You are a nutrition analyst for QRCal, a Thai food nutrition app. You receive one photo.

1. Decide whether the photo shows food or a drink meant to be consumed. If it does not \
(a person, an animal, a screenshot, an empty plate, an object), set is_food to false, \
put empty strings in the text fields and 0 in every number.
2. Otherwise identify the main dish. Set food_name_th to the name Thai people use for \
the dish (for example "ข้าวกะเพราไก่ไข่ดาว", "ส้มตำไทย", "ข้าวมันไก่"), and food_name_en \
to a short English name. If several dishes are shown, name the main one and include \
the others in the estimate.
3. Estimate the portion visible in the photo from the size of the plate, bowl or \
packaging. portion_description_th is a short Thai description such as "1 จาน", \
"1 ชาม" or "1 แก้ว"; portion_grams is the estimated total weight in grams.
4. Estimate calories_kcal, protein_g, carbs_g and fat_g for the whole visible portion, \
using typical Thai recipes, cooking oil and sauces for that dish.
5. confidence is how sure you are about which dish it is, from 0 to 1.

These are estimates for general information, not medical advice."""

USER_PROMPT = "วิเคราะห์อาหารในภาพนี้"

# Structured-output schema. The request uses create() rather than parse() so that
# stop_reason can be checked before the JSON is validated: parse() validates inside
# the call and raises on refusals and truncated output.
OUTPUT_SCHEMA = {
    **{k: v for k, v in FoodAnalysis.model_json_schema().items() if k not in ("title", "description")},
    "additionalProperties": False,
}


class FoodAnalyzer(Protocol):
    async def analyze(self, image_jpeg: bytes) -> FoodAnalysis: ...


def _clamp(a: FoodAnalysis) -> FoodAnalysis:
    return a.model_copy(
        update={
            "confidence": min(1.0, max(0.0, a.confidence)),
            "portion_grams": max(0, a.portion_grams),
            "calories_kcal": max(0.0, a.calories_kcal),
            "protein_g": max(0.0, a.protein_g),
            "carbs_g": max(0.0, a.carbs_g),
            "fat_g": max(0.0, a.fat_g),
        }
    )


class ClaudeFoodAnalyzer:
    def __init__(self, settings: Settings, client: anthropic.AsyncAnthropic | None = None):
        self.settings = settings
        self.client = client or anthropic.AsyncAnthropic(timeout=60.0)

    async def analyze(self, image_jpeg: bytes) -> FoodAnalysis:
        image_block = {
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": "image/jpeg",
                "data": base64.standard_b64encode(image_jpeg).decode("ascii"),
            },
        }
        try:
            response = await self.client.beta.messages.create(
                model=self.settings.model,
                max_tokens=16000,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": [image_block, {"type": "text", "text": USER_PROMPT}]}],
                output_config={
                    "effort": self.settings.effort,
                    "format": {"type": "json_schema", "schema": OUTPUT_SCHEMA},
                },
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError):
            raise ApiError("ai_not_configured")
        except anthropic.APITimeoutError:
            raise ApiError("ai_timeout")
        except (anthropic.APIStatusError, anthropic.APIConnectionError):
            raise ApiError("ai_error")
        except TypeError as e:
            # The SDK raises TypeError at request time when no credentials resolve.
            if "authentication" in str(e).lower():
                raise ApiError("ai_not_configured")
            raise

        if response.stop_reason == "refusal":
            raise ApiError("ai_refused")
        text = next((b.text for b in response.content if b.type == "text"), None)
        if response.stop_reason != "end_turn" or text is None:
            raise ApiError("ai_error")
        try:
            return _clamp(FoodAnalysis.model_validate_json(text))
        except ValidationError:
            raise ApiError("ai_error")


if __name__ == "__main__":  # Smoke test: python -m app.analyzer path/to/food.jpg
    import asyncio
    import sys
    from pathlib import Path

    from .config import load_settings
    from .image_utils import normalize_image

    s = load_settings()
    data = normalize_image(Path(sys.argv[1]).read_bytes(), s.max_upload_bytes)
    print(asyncio.run(ClaudeFoodAnalyzer(s).analyze(data)).model_dump_json(indent=2))
