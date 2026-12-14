import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(db_path=tmp_path / "test.db", upload_dir=tmp_path / "uploads")


@pytest.fixture
def client(settings) -> TestClient:
    with TestClient(create_app(settings)) as c:
        yield c


@pytest.fixture
def sample():
    from app.schemas import FoodAnalysis

    return FoodAnalysis(
        is_food=True,
        food_name_th="ข้าวกะเพราไก่ไข่ดาว",
        food_name_en="Basil chicken with fried egg on rice",
        confidence=0.95,
        portion_description_th="1 จาน",
        portion_grams=400,
        calories_kcal=620,
        protein_g=33.0,
        carbs_g=72.0,
        fat_g=22.0,
    )
