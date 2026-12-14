import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(db_path=tmp_path / "test.db", upload_dir=tmp_path / "uploads")


class FakeAnalyzer:
    def __init__(self, result):
        self.result = result
        self.calls = 0

    async def analyze(self, image_jpeg: bytes):
        self.calls += 1
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


@pytest.fixture
def make_client(settings):
    clients = []

    def _make(result=None) -> TestClient:
        c = TestClient(create_app(settings, analyzer=FakeAnalyzer(result)))
        c.__enter__()
        clients.append(c)
        return c

    yield _make
    for c in clients:
        c.__exit__(None, None, None)


@pytest.fixture
def client(make_client) -> TestClient:
    return make_client()


@pytest.fixture
def jpeg() -> bytes:
    import io

    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", (64, 48), (200, 150, 50)).save(buf, format="JPEG")
    return buf.getvalue()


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
