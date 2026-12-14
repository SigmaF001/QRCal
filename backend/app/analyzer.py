"""Food recognition by zero-shot CLIP classification against the food catalog."""
from __future__ import annotations

import asyncio
import logging
import threading
from typing import Protocol, Sequence

import numpy as np

from .errors import ApiError
from .food_catalog import NON_FOOD_PROMPTS, FoodItem
from .schemas import FoodAnalysis

log = logging.getLogger(__name__)

# CLIP's learned temperature (logit scale) for ViT-B/16.
LOGIT_SCALE = 100.0

NOT_FOOD = FoodAnalysis(
    is_food=False, food_name_th="", food_name_en="", confidence=0.0, portion_description_th="",
    portion_grams=0, calories_kcal=0, protein_g=0, carbs_g=0, fat_g=0,
)


class FoodAnalyzer(Protocol):
    async def analyze(self, image_jpeg: bytes) -> FoodAnalysis: ...


class Embedder(Protocol):
    def load(self) -> None: ...
    def embed_texts(self, prompts: list[str]) -> np.ndarray: ...
    def embed_image(self, image_jpeg: bytes) -> np.ndarray: ...


# Several phrasings per dish, averaged ("prompt ensembling"): steadier than one prompt.
PROMPT_TEMPLATES: tuple[str, ...] = (
    "a photo of {}, a type of food",
    "a close-up photo of {}",
    "a photo of a serving of {}",
    "a food photo of {} at a Thai restaurant",
)


def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


class ZeroShotFoodAnalyzer:
    def __init__(self, embedder: Embedder, foods: Sequence[FoodItem]):
        self.embedder = embedder
        self.foods = tuple(foods)
        self._text_embeds: np.ndarray | None = None
        self._lock = threading.Lock()

    def _ensure_ready(self) -> np.ndarray:
        with self._lock:
            if self._text_embeds is None:
                self.embedder.load()
                k = len(PROMPT_TEMPLATES)
                prompts = [t.format(f.prompt) for f in self.foods for t in PROMPT_TEMPLATES]
                embeds = self.embedder.embed_texts(prompts + list(NON_FOOD_PROMPTS))
                food = _unit(embeds[: len(prompts)].reshape(len(self.foods), k, -1).mean(axis=1))
                self._text_embeds = np.vstack([food, embeds[len(prompts):]])
            return self._text_embeds

    async def analyze_ready(self) -> None:
        """Load the model and label embeddings (call at startup to avoid a slow first request)."""
        try:
            await asyncio.to_thread(self._ensure_ready)
        except Exception:
            log.exception("Could not load the food recognition model")
            raise ApiError("ai_unavailable")

    def _classify(self, image_jpeg: bytes) -> FoodAnalysis:
        text = self._ensure_ready()
        logits = LOGIT_SCALE * (text @ self.embedder.embed_image(image_jpeg))
        probs = np.exp(logits - logits.max())
        probs /= probs.sum()

        n = len(self.foods)
        best = int(np.argmax(probs))
        food_mass = float(probs[:n].sum())
        if best >= n:
            return NOT_FOOD
        item = self.foods[best]
        return FoodAnalysis(
            is_food=True,
            food_name_th=item.name_th,
            food_name_en=item.name_en,
            confidence=float(probs[best]) / food_mass,
            portion_description_th=item.portion_description_th,
            portion_grams=item.portion_grams,
            calories_kcal=item.calories_kcal,
            protein_g=item.protein_g,
            carbs_g=item.carbs_g,
            fat_g=item.fat_g,
        )

    async def analyze(self, image_jpeg: bytes) -> FoodAnalysis:
        if self._text_embeds is None:
            await self.analyze_ready()
        try:
            return await asyncio.to_thread(self._classify, image_jpeg)
        except ApiError:
            raise
        except Exception:
            log.exception("Food recognition failed")
            raise ApiError("ai_error")
