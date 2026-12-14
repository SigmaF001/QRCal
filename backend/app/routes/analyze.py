"""POST /api/analyze: validate an upload, run the AI, store a pending record."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, File, Request, UploadFile

from ..errors import ApiError
from ..image_utils import normalize_image
from ..schemas import AnalysisRecord

router = APIRouter(prefix="/api")


@router.post("/analyze", status_code=201, response_model=AnalysisRecord)
async def analyze(request: Request, file: UploadFile = File(...)) -> AnalysisRecord:
    state = request.app.state
    settings = state.settings
    data = await file.read(settings.max_upload_bytes + 1)
    image = normalize_image(data, settings.max_upload_bytes)

    result = await state.analyzer.analyze(image)
    if not result.is_food:
        raise ApiError("not_food")

    filename = f"{uuid.uuid4().hex}.jpg"
    (settings.upload_dir / filename).write_bytes(image)
    return state.repo.get(state.repo.insert(result, filename))
