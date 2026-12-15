"""Download the CLIP model, make the small image model, and pre-compute the menu's labels.

Run once at build time (`python -m app.prepare_model`) so the server starts quickly, works
offline, and keeps only a small image model in RAM:
- QRCAL_VISION_MODEL set → an 8-bit weight-only image model is written there (~165 MB RAM
  instead of ~430 MB, same results in practice);
- QRCAL_LABEL_CACHE → the text embeddings of the menu, so the text model is never loaded.
"""
from __future__ import annotations

from .analyzer import ZeroShotFoodAnalyzer
from .clip_model import ClipModel, quantize_vision_model
from .config import load_settings
from .food_catalog import FOODS


def main() -> None:
    settings = load_settings()
    if settings.vision_model and not settings.vision_model.is_file():
        quantize_vision_model(settings.clip_repo, settings.vision_model)
        print(f"int8 image model written to {settings.vision_model}")
    model = ClipModel(settings.clip_repo, settings.clip_variant, vision_path=settings.vision_model)
    labels = ZeroShotFoodAnalyzer(model, FOODS, settings.label_cache)._ensure_ready()
    print(f"CLIP model ready; {len(labels)} label embeddings cached at {settings.label_cache}")


if __name__ == "__main__":
    main()
