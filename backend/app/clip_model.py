"""CLIP (ViT-B/16) image and text embeddings with ONNX Runtime, CPU only.

The ONNX export and tokenizer are fetched from the Hugging Face Hub on first use
and cached (~600 MB on disk). No GPU, PyTorch or API key is needed.
"""
from __future__ import annotations

import io
import threading
from pathlib import Path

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
    """The image model is what the server needs per request; the text model only computes the
    label embeddings once (and can be skipped entirely when they are cached)."""

    def __init__(
        self, repo: str = DEFAULT_REPO, variant: str = "", local_files_only: bool = False,
        vision_path: Path | None = None, threads: int = 0,
    ):
        self.repo = repo
        self.vision_path = vision_path  # a local image-model file (e.g. from quantize_vision_model)
        self.threads = threads  # 0 = ONNX Runtime decides; 1 suits tiny shared CPUs (free hosting)
        self.suffix = f"_{variant}" if variant else ""
        self.name = f"{repo}{self.suffix}"
        self.local_files_only = local_files_only
        self._lock = threading.Lock()
        self._vision = self._text = self._tokenizer = None

    def _fetch(self, name: str) -> str:
        from huggingface_hub import hf_hub_download

        return hf_hub_download(self.repo, name, local_files_only=self.local_files_only)

    def _open(self, path: str):
        import onnxruntime as ort

        opts = ort.SessionOptions()
        if self.threads:
            opts.intra_op_num_threads = self.threads
            opts.inter_op_num_threads = 1
        opts.log_severity_level = 3
        opts.enable_cpu_mem_arena = False  # lower peak RAM (fits small free hosting instances)
        return ort.InferenceSession(path, opts, providers=["CPUExecutionProvider"])

    def _session(self, name: str):
        return self._open(self._fetch(name))

    def load_image_model(self) -> None:
        with self._lock:
            if self._vision is None:
                if self.vision_path:
                    self._vision = self._open(str(self.vision_path))
                else:
                    self._vision = self._session(f"onnx/vision_model{self.suffix}.onnx")

    def _load_text_model(self) -> None:
        with self._lock:
            if self._text is None:
                from tokenizers import Tokenizer

                self._tokenizer = Tokenizer.from_file(self._fetch("tokenizer.json"))
                self._text = self._session(f"onnx/text_model{self.suffix}.onnx")

    def release_text_model(self) -> None:
        with self._lock:
            self._text = self._tokenizer = None

    def embed_texts(self, prompts: list[str]) -> np.ndarray:
        self._load_text_model()
        rows = []
        for prompt in prompts:  # one at a time: no padding, so the EOS pooling is exact
            ids = np.array([self._tokenizer.encode(prompt).ids], dtype=np.int64)
            rows.append(self._text.run(None, {"input_ids": ids})[0][0])
        return _normalize(np.stack(rows))

    def embed_image(self, image_jpeg: bytes) -> np.ndarray:
        pixels = preprocess(Image.open(io.BytesIO(image_jpeg)))
        return _normalize(self._vision.run(None, {"pixel_values": pixels})[0][0])


def quantize_vision_model(repo: str, dst: Path, local_files_only: bool = False) -> None:
    """Write an 8-bit weight-only copy of the image model (~100 MB, ~165 MB RAM instead of ~430 MB).

    Only the weights are int8 (MatMulNBits, blocks of 32); activations stay float32, so the
    results are practically unchanged. Needs the `onnx` package; run at build time, not per request.
    """
    import onnx
    from huggingface_hub import hf_hub_download
    from onnxruntime.quantization.matmul_nbits_quantizer import (
        DefaultWeightOnlyQuantConfig,
        MatMulNBitsQuantizer,
    )

    src = hf_hub_download(repo, "onnx/vision_model.onnx", local_files_only=local_files_only)
    config = DefaultWeightOnlyQuantConfig(block_size=32, is_symmetric=True, bits=8)
    quantizer = MatMulNBitsQuantizer(onnx.load(src), algo_config=config)
    quantizer.process()
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    quantizer.model.save_model_to_file(str(dst), False)
