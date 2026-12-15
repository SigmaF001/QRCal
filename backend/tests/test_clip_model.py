import io

import numpy as np
import pytest
from PIL import Image

from app.clip_model import DEFAULT_REPO, IMAGE_MEAN, IMAGE_STD, ClipModel, preprocess
from app.food_catalog import FOODS
from app.analyzer import ZeroShotFoodAnalyzer
from app.config import BACKEND_DIR


def test_preprocess_shape_and_dtype():
    arr = preprocess(Image.new("RGB", (640, 480)))
    assert arr.shape == (1, 3, 224, 224) and arr.dtype == np.float32


def test_preprocess_center_crops_wide_image():
    img = Image.new("RGB", (600, 200), (255, 0, 0))
    img.paste((0, 0, 255), (0, 0, 100, 200))  # blue strip at the far left is cropped away
    arr = preprocess(img)
    red = (1.0 - IMAGE_MEAN[0]) / IMAGE_STD[0]
    assert np.allclose(arr[0, 0], red, atol=0.05)


def test_preprocess_normalizes_with_clip_stats():
    arr = preprocess(Image.new("RGB", (224, 224), (128, 128, 128)))
    expected = (128 / 255 - np.array(IMAGE_MEAN)) / np.array(IMAGE_STD)
    assert np.allclose(arr[0, :, 100, 100], expected, atol=1e-5)


def _cached_model():
    try:
        model = ClipModel(local_files_only=True)
        model.load_image_model()
        return model
    except Exception:
        return None


REAL = _cached_model()
MOCKUP = BACKEND_DIR.parent / "docs" / "assets" / "ui-reference.png"


def _crop(box) -> bytes:
    buf = io.BytesIO()
    Image.open(MOCKUP).convert("RGB").crop(box).save(buf, format="JPEG")
    return buf.getvalue()


@pytest.mark.skipif(REAL is None, reason="CLIP model files not downloaded")
@pytest.mark.parametrize(
    "box, expected",
    [
        ((655, 405, 898, 670), "ข้าวกะเพราไก่ไข่ดาว"),
        ((1226, 612, 1298, 686), "ข้าวมันไก่"),
        ((1226, 425, 1298, 497), "ข้าวกะเพราไก่ไข่ดาว"),  # 72 px thumbnail
        ((1226, 519, 1298, 592), "ส้มตำไทย"),  # 72 px thumbnail, needs prompt ensembling
        ((1290, 870, 1475, 995), None),  # cartoon robot mascot → not food
        ((360, 210, 830, 285), None),  # heading text → not food
    ],
)
async def test_real_model_on_mockup_photos(box, expected):
    result = await ZeroShotFoodAnalyzer(REAL, FOODS).analyze(_crop(box))
    if expected is None:
        assert result.is_food is False
    else:
        assert result.is_food and result.food_name_th == expected


@pytest.mark.skipif(REAL is None, reason="CLIP model files not downloaded")
def test_image_model_loads_without_text_model():
    model = ClipModel(local_files_only=True)
    model.load_image_model()
    assert model._vision is not None and model._text is None
    model.embed_texts(["a photo of rice"])  # text model loads on demand
    model.release_text_model()
    assert model._text is None


@pytest.mark.skipif(REAL is None, reason="CLIP model files not downloaded")
async def test_int8_weight_only_vision_model_keeps_accuracy(tmp_path):
    from app.clip_model import quantize_vision_model

    dst = tmp_path / "vision_int8.onnx"
    quantize_vision_model(DEFAULT_REPO, dst, local_files_only=True)
    assert dst.stat().st_size < 150_000_000  # ~100 MB instead of 345 MB

    small = ClipModel(local_files_only=True, vision_path=dst)
    analyzer = ZeroShotFoodAnalyzer(small, FOODS)
    for box, expected in [((655, 405, 898, 670), "ข้าวกะเพราไก่ไข่ดาว"), ((1290, 870, 1475, 995), None)]:
        r = await analyzer.analyze(_crop(box))
        assert (r.food_name_th if r.is_food else None) == expected


@pytest.mark.skipif(REAL is None, reason="CLIP model files not downloaded")
def test_thread_count_is_applied():
    model = ClipModel(local_files_only=True, threads=1)
    model.load_image_model()
    assert model._vision.get_session_options().intra_op_num_threads == 1
