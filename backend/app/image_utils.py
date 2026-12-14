"""Validate uploaded images and normalize them for the vision model."""
from __future__ import annotations

import io

from PIL import Image, ImageOps, UnidentifiedImageError

from .errors import ApiError

MAX_EDGE = 1568
ALLOWED_FORMATS = {"JPEG", "PNG"}
# Refuse decompression bombs well before Pillow's own warning threshold.
Image.MAX_IMAGE_PIXELS = 60_000_000


def normalize_image(data: bytes, max_bytes: int) -> bytes:
    """Return an RGB JPEG whose longest edge is at most MAX_EDGE.

    Raises ApiError("file_too_large" | "unsupported_type" | "invalid_image").
    """
    if len(data) > max_bytes:
        raise ApiError("file_too_large")
    try:
        img = Image.open(io.BytesIO(data))
    except (UnidentifiedImageError, Image.DecompressionBombError):
        raise ApiError("invalid_image")
    if img.format not in ALLOWED_FORMATS:
        raise ApiError("unsupported_type")
    try:
        img.load()
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info:
            rgba = img.convert("RGBA")
            img = Image.new("RGB", rgba.size, (255, 255, 255))
            img.paste(rgba, mask=rgba.getchannel("A"))
        else:
            img = img.convert("RGB")
        img.thumbnail((MAX_EDGE, MAX_EDGE))
        out = io.BytesIO()
        img.save(out, format="JPEG", quality=85)
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise ApiError("invalid_image")
    return out.getvalue()
