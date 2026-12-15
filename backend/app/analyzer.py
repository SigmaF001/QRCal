"""Food recognition by zero-shot CLIP classification against the food catalog."""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import threading
from pathlib import Path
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
    name: str  # identifies the model, so cached label embeddings are not reused across models

    def load_image_model(self) -> None: ...
    def embed_texts(self, prompts: list[str]) -> np.ndarray: ...  # loads the text model if needed
    def release_text_model(self) -> None: ...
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
    def __init__(self, embedder: Embedder, foods: Sequence[FoodItem], cache_path: Path | None = None):
        self.embedder = embedder
        self.foods = tuple(foods)
        self.cache_path = cache_path
        self._text_embeds: np.ndarray | None = None
        self._lock = threading.Lock()

    def _prompts(self) -> tuple[list[str], str]:
        prompts = [t.format(f.prompt) for f in self.foods for t in PROMPT_TEMPLATES] + list(NON_FOOD_PROMPTS)
        key_src = json.dumps([getattr(self.embedder, "name", ""), PROMPT_TEMPLATES, prompts], ensure_ascii=False)
        return prompts, hashlib.sha256(key_src.encode()).hexdigest()

    def _read_cache(self, key: str) -> np.ndarray | None:
        if not self.cache_path or not self.cache_path.is_file():
            return None
        try:
            with np.load(self.cache_path) as data:
                if str(data["key"]) == key:
                    return data["embeds"]
        except Exception:
            log.warning("Ignoring unreadable label cache %s", self.cache_path)
        return None

    def _write_cache(self, key: str, embeds: np.ndarray) -> None:
        if not self.cache_path:
            return
        try:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cache_path, "wb") as f:
                np.savez(f, key=np.array(key), embeds=embeds)
        except OSError:
            log.warning("Could not write label cache %s", self.cache_path)

    def _compute_labels(self, prompts: list[str]) -> np.ndarray:
        n_food = len(self.foods) * len(PROMPT_TEMPLATES)
        embeds = self.embedder.embed_texts(prompts)
        self.embedder.release_text_model()  # only needed once; frees its memory
        food = _unit(embeds[:n_food].reshape(len(self.foods), len(PROMPT_TEMPLATES), -1).mean(axis=1))
        return np.vstack([food, embeds[n_food:]])

    def _ensure_ready(self) -> np.ndarray:
        with self._lock:
            if self._text_embeds is None:
                self.embedder.load_image_model()
                prompts, key = self._prompts()
                embeds = self._read_cache(key)
                if embeds is None:
                    embeds = self._compute_labels(prompts)
                    self._write_cache(key, embeds)
                self._text_embeds = embeds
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
