"""Pydantic models shared by the analyzer, database and API."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class FoodAnalysis(BaseModel):
    """Structured output requested from the vision model (no Field constraints:
    structured outputs do not enforce them; the analyzer clamps instead)."""

    is_food: bool
    food_name_th: str
    food_name_en: str
    confidence: float
    portion_description_th: str
    portion_grams: int
    calories_kcal: float
    protein_g: float
    carbs_g: float
    fat_g: float


class AnalysisRecord(BaseModel):
    id: int
    created_at: datetime
    saved: bool
    image_url: str
    food_name_th: str
    food_name_en: str
    confidence: float
    portion_description_th: str
    portion_grams: int
    calories_kcal: float
    protein_g: float
    carbs_g: float
    fat_g: float
