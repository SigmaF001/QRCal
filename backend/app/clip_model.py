"""CLIP (ViT-B/16) image and text embeddings with ONNX Runtime, CPU only.

The ONNX export and tokenizer are fetched from the Hugging Face Hub on first use
and cached (~600 MB). No GPU, PyTorch or API key is needed.
"""
from __future__ import annotations

import io
import threading

import numpy as np
from PIL import Image

DEFAULT_REPO = "Xenova/clip-vit-base-patch16"
IMAGE_SIZE = 224
IMAGE_MEAN = (0.48145466, 0.4578275, 0.40821073)
IMAGE_STD = (0.26862954, 0.26130258, 0.27577711)


def preprocess(img: Image.Image) -> np.ndarray:
    """CLIP preprocessing: shortest edge → 224 (bicubic), centre crop 224, normalise. Returns NCHW."""
    img = img.convert("RGB")
    w, h = img.size
    scale = IMAGE_SIZE / min(w, h)
    img = img.resize((max(IMAGE_SIZE, round(w * scale)), max(IMAGE_SIZE, round(h * scale))), Image.BICUBIC)
    w, h = img.size
    left, top = (w - IMAGE_SIZE) // 2, (h - IMAGE_SIZE) // 2
    img = img.crop((left, top, left + IMAGE_SIZE, top + IMAGE_SIZE))
    arr = np.asarray(img, dtype=np.float32) / 255.0
    arr = (arr - np.array(IMAGE_MEAN, dtype=np.float32)) / np.array(IMAGE_STD, dtype=np.float32)
    return arr.transpose(2, 0, 1)[None].astype(np.float32)


def _normalize(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


class ClipModel:
    def __init__(self, repo: str = DEFAULT_REPO, variant: str = "", local_files_only: bool = False):
        self.repo = repo
        self.suffix = f"_{variant}" if variant else ""
        self.local_files_only = local_files_only
        self._lock = threading.Lock()
        self._vision = self._text = self._tokenizer = None

    def load(self) -> None:
        with self._lock:
            if self._vision is not None:
                return
            import onnxruntime as ort
            from huggingface_hub import hf_hub_download
            from tokenizers import Tokenizer

            def fetch(name: str) -> str:
                return hf_hub_download(self.repo, name, local_files_only=self.local_files_only)

            opts = ort.SessionOptions()
            opts.log_severity_level = 3
            cpu = ["CPUExecutionProvider"]
            self._tokenizer = Tokenizer.from_file(fetch("tokenizer.json"))
            self._text = ort.InferenceSession(fetch(f"onnx/text_model{self.suffix}.onnx"), opts, providers=cpu)
            self._vision = ort.InferenceSession(fetch(f"onnx/vision_model{self.suffix}.onnx"), opts, providers=cpu)

    def embed_texts(self, prompts: list[str]) -> np.ndarray:
        rows = []
        for prompt in prompts:  # one at a time: no padding, so the EOS pooling is exact
            ids = np.array([self._tokenizer.encode(prompt).ids], dtype=np.int64)
            rows.append(self._text.run(None, {"input_ids": ids})[0][0])
        return _normalize(np.stack(rows))

    def embed_image(self, image_jpeg: bytes) -> np.ndarray:
        pixels = preprocess(Image.open(io.BytesIO(image_jpeg)))
        return _normalize(self._vision.run(None, {"pixel_values": pixels})[0][0])
