"""Application settings, read from environment variables (and backend/.env)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    db_path: Path
    upload_dir: Path
    model: str = "claude-opus-5-5"
    effort: str = "medium"
    cors_origins: list[str] = field(default_factory=lambda: ["http://localhost:5173"])
    max_upload_bytes: int = 10 * 1024 * 1024


def load_settings() -> Settings:
    load_dotenv(BACKEND_DIR / ".env")
    data_dir = BACKEND_DIR / "data"
    origins = os.getenv("QRCAL_CORS_ORIGINS", "http://localhost:5173")
    return Settings(
        db_path=Path(os.getenv("QRCAL_DB_PATH", data_dir / "qrcal.db")),
        upload_dir=Path(os.getenv("QRCAL_UPLOAD_DIR", data_dir / "uploads")),
        model=os.getenv("QRCAL_MODEL", "claude-opus-5-5"),
        effort=os.getenv("QRCAL_EFFORT", "medium"),
        cors_origins=[o.strip() for o in origins.split(",") if o.strip()],
    )
