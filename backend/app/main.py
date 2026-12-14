"""FastAPI application factory."""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .analyzer import FoodAnalyzer, ZeroShotFoodAnalyzer
from .clip_model import ClipModel
from .config import Settings, load_settings
from .db import Repository
from .food_catalog import FOODS
from .errors import ApiError
from .routes import analyze, history

UNSAVED_TTL = timedelta(hours=24)


def purge_stale(repo: Repository, upload_dir) -> None:
    for filename in repo.purge_unsaved(datetime.now(timezone.utc) - UNSAVED_TTL):
        (upload_dir / filename).unlink(missing_ok=True)


def create_app(settings: Settings | None = None, analyzer: FoodAnalyzer | None = None) -> FastAPI:
    settings = settings or load_settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)

    repo = Repository(settings.db_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        purge_stale(repo, settings.upload_dir)
        warm_up = getattr(app.state.analyzer, "analyze_ready", None)
        task = asyncio.create_task(warm_up()) if warm_up else None  # load the model in the background
        yield
        if task and not task.done():
            task.cancel()

    app = FastAPI(title="QRCal API", lifespan=lifespan)
    app.state.settings = settings
    app.state.repo = repo
    app.state.analyzer = analyzer or ZeroShotFoodAnalyzer(
        ClipModel(settings.clip_repo, settings.clip_variant), FOODS
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["*"],
    )

    @app.exception_handler(ApiError)
    async def handle_api_error(_: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": {"code": exc.code, "message": exc.message}},
        )

    @app.get("/api/health")
    async def health() -> dict:
        return {"status": "ok"}

    app.include_router(analyze.router)
    app.include_router(history.router)
    return app


app = create_app()
