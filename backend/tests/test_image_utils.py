import io

import pytest
from PIL import Image

from app.errors import ApiError
from app.image_utils import MAX_EDGE, normalize_image

MAX = 10 * 1024 * 1024


def _encode(img: Image.Image, fmt: str, **kw) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=fmt, **kw)
    return buf.getvalue()


def make_png(w, h, mode="RGB") -> bytes:
    return _encode(Image.new(mode, (w, h), (200, 100, 50, 128)[: len(mode)]), "PNG")


def make_jpeg(w, h, orientation=None) -> bytes:
    img = Image.new("RGB", (w, h), (10, 120, 30))
    if orientation is None:
        return _encode(img, "JPEG")
    exif = Image.Exif()
    exif[0x0112] = orientation
    return _encode(img, "JPEG", exif=exif.tobytes())


def make_gif() -> bytes:
    return _encode(Image.new("P", (10, 10)), "GIF")


def _open(data: bytes) -> Image.Image:
    return Image.open(io.BytesIO(data))


def test_png_with_alpha_becomes_rgb_jpeg():
    img = _open(normalize_image(make_png(200, 100, mode="RGBA"), MAX))
    assert img.format == "JPEG" and img.mode == "RGB" and img.size == (200, 100)


def test_large_image_downscaled_keeps_ratio():
    assert MAX_EDGE == 1568
    img = _open(normalize_image(make_jpeg(4000, 3000), MAX))
    assert img.size == (1568, 1176)


def test_exif_orientation_applied():
    img = _open(normalize_image(make_jpeg(400, 200, orientation=6), MAX))
    assert img.size == (200, 400)


def test_over_limit_rejected():
    with pytest.raises(ApiError) as e:
        normalize_image(b"x" * (MAX + 1), MAX)
    assert e.value.code == "file_too_large"


def test_gif_rejected():
    with pytest.raises(ApiError) as e:
        normalize_image(make_gif(), MAX)
    assert e.value.code == "unsupported_type"


def test_fake_jpg_rejected():
    with pytest.raises(ApiError) as e:
        normalize_image(b"%PDF-1.4 not an image", MAX)
    assert e.value.code == "invalid_image"


def test_truncated_jpeg_rejected():
    data = make_jpeg(300, 300)
    with pytest.raises(ApiError) as e:
        normalize_image(data[: len(data) // 2], MAX)
    assert e.value.code == "invalid_image"


def test_transparent_png_flattened_on_white():
    data = _encode(Image.new("RGBA", (20, 20), (0, 0, 0, 0)), "PNG")
    r, g, b = _open(normalize_image(data, MAX)).getpixel((10, 10))
    assert min(r, g, b) > 240


def test_header_truncated_jpeg_rejected():
    data = make_jpeg(300, 300, orientation=1)
    for cut in (30, 60, 120):
        with pytest.raises(ApiError) as e:
            normalize_image(data[:cut], MAX)
        assert e.value.code == "invalid_image"


def test_mpo_multi_picture_jpeg_accepted():
    first = Image.new("RGB", (300, 200), (200, 100, 50))
    buf = io.BytesIO()
    first.save(buf, format="MPO", save_all=True, append_images=[Image.new("RGB", (300, 200))])
    assert Image.open(io.BytesIO(buf.getvalue())).format == "MPO"
    img = _open(normalize_image(buf.getvalue(), MAX))
    assert img.format == "JPEG" and img.size == (300, 200)


@pytest.mark.filterwarnings("ignore::PIL.Image.DecompressionBombWarning")
def test_huge_pixel_count_rejected_before_decoding():
    # 10000x10000 single-colour PNG: tiny file, 100M pixels once decoded.
    data = _encode(Image.new("L", (10000, 10000)), "PNG", optimize=True)
    assert len(data) < MAX
    with pytest.raises(ApiError) as e:
        normalize_image(data, MAX)
    assert e.value.code == "invalid_image"
