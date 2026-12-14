import numpy as np
import pytest

from app.analyzer import PROMPT_TEMPLATES, ZeroShotFoodAnalyzer
from app.errors import ApiError
from app.food_catalog import NON_FOOD_PROMPTS, FoodItem

FOODS = (
    FoodItem("kaprao", "ข้าวกะเพราไก่ไข่ดาว", "Basil chicken with fried egg on rice", "kaprao", "1 จาน", 400, 620, 30, 70, 24),
    FoodItem("somtam", "ส้มตำไทย", "Green papaya salad", "somtam", "1 จาน", 200, 120, 4, 22, 2),
    FoodItem("water", "น้ำเปล่า", "Water", "water", "1 แก้ว", 250, 0, 0, 0, 0),
)


class FakeEmbedder:
    """Each prompt gets its own axis; the image vector is set per test."""

    def __init__(self, fail_load=False):
        self.fail_load = fail_load
        self.prompts = []
        self.image_vector = None
        self.loads = 0

    def load(self):
        self.loads += 1
        if self.fail_load:
            raise OSError("model download failed")

    def embed_texts(self, prompts):
        self.prompts = list(prompts)
        return np.eye(len(prompts), dtype=np.float32)

    def embed_image(self, image_jpeg):
        return self.image_vector

    def point_at(self, weights: dict):
        v = np.zeros(len(self.prompts), dtype=np.float32)
        for prompts, w in weights.items():
            for prompt in prompts if isinstance(prompts, tuple) else (prompts,):
                v[self.prompts.index(prompt)] = w
        self.image_vector = v / np.linalg.norm(v)


@pytest.fixture
def embedder():
    return FakeEmbedder()


@pytest.fixture
async def analyzer(embedder):
    a = ZeroShotFoodAnalyzer(embedder, FOODS)
    await a.analyze_ready()
    return a


def food_prompt(key):
    """All phrasings of one dish; the fake image vector points at each of them."""
    return tuple(t.format(key) for t in PROMPT_TEMPLATES)


async def test_top_food_returns_catalog_nutrition(analyzer, embedder):
    embedder.point_at({food_prompt("kaprao"): 1.0})
    r = await analyzer.analyze(b"jpeg")
    assert r.is_food and r.food_name_th == "ข้าวกะเพราไก่ไข่ดาว" and r.food_name_en.startswith("Basil")
    assert (r.portion_description_th, r.portion_grams) == ("1 จาน", 400)
    assert (r.calories_kcal, r.protein_g, r.carbs_g, r.fat_g) == (620, 30, 70, 24)
    assert r.confidence > 0.95


async def test_uncertain_between_two_foods_gives_split_confidence(analyzer, embedder):
    embedder.point_at({food_prompt("kaprao"): 1.0, food_prompt("somtam"): 1.0})
    r = await analyzer.analyze(b"jpeg")
    assert r.is_food and 0.4 < r.confidence < 0.6


async def test_non_food_top_label_means_not_food(analyzer, embedder):
    embedder.point_at({NON_FOOD_PROMPTS[0]: 1.0})
    r = await analyzer.analyze(b"jpeg")
    assert r.is_food is False and r.calories_kcal == 0


async def test_zero_calorie_item_is_still_food(analyzer, embedder):
    embedder.point_at({food_prompt("water"): 1.0})
    r = await analyzer.analyze(b"jpeg")
    assert r.is_food and r.food_name_th == "น้ำเปล่า" and r.calories_kcal == 0


async def test_model_load_failure_maps_to_ai_unavailable():
    a = ZeroShotFoodAnalyzer(FakeEmbedder(fail_load=True), FOODS)
    with pytest.raises(ApiError) as e:
        await a.analyze(b"jpeg")
    assert e.value.code == "ai_unavailable" and e.value.status_code == 503


async def test_model_loaded_once(embedder):
    a = ZeroShotFoodAnalyzer(embedder, FOODS)
    await a.analyze_ready()
    embedder.point_at({food_prompt("somtam"): 1.0})
    await a.analyze(b"x")
    await a.analyze(b"x")
    assert embedder.loads == 1


async def test_inference_error_maps_to_ai_error(analyzer, embedder):
    def boom(_):
        raise RuntimeError("onnx failed")

    embedder.embed_image = boom
    with pytest.raises(ApiError) as e:
        await analyzer.analyze(b"jpeg")
    assert e.value.code == "ai_error"


async def test_each_dish_is_described_several_ways(embedder):
    await ZeroShotFoodAnalyzer(embedder, FOODS).analyze_ready()
    assert len(PROMPT_TEMPLATES) >= 3
    for key in ("kaprao", "somtam", "water"):
        assert set(food_prompt(key)) <= set(embedder.prompts)
