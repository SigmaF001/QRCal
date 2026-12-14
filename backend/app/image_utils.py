"""Validate uploaded images and normalize them for the vision model."""
from __future__ import annotations

import io

from PIL import Image, ImageOps

from .errors import ApiError

MAX_EDGE = 1568
# MPO is a JPEG with extra frames (iPhone HDR/depth, many Samsung photos); the first frame is used.
ALLOWED_FORMATS = {"JPEG", "PNG", "MPO"}
# Reject decompression bombs before decoding: 50 MP covers any phone camera.
MAX_PIXELS = 50_000_000
DECODE_ERRORS = (OSError, ValueError, SyntaxError, EOFError, Image.DecompressionBombError)


def normalize_image(data: bytes, max_bytes: int) -> bytes:
    """Return an RGB JPEG whose longest edge is at most MAX_EDGE.

    Raises ApiError("file_too_large" | "unsupported_type" | "invalid_image").
    """
    if len(data) > max_bytes:
        raise ApiError("file_too_large")
    try:
        img = Image.open(io.BytesIO(data))
    except DECODE_ERRORS:  # includes UnidentifiedImageError and header truncation
        raise ApiError("invalid_image")
    if img.format not in ALLOWED_FORMATS:
        raise ApiError("unsupported_type")
    if img.width * img.height > MAX_PIXELS:
        raise ApiError("invalid_image")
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
    except DECODE_ERRORS:
        raise ApiError("invalid_image")
    return out.getvalue()
