"""History endpoints and stored image serving."""
from __future__ import annotations

from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import FileResponse

from ..errors import ApiError
from ..schemas import AnalysisRecord

router = APIRouter(prefix="/api")


def _found(value):
    if value is None:
        raise ApiError("not_found")
    return value


@router.get("/history", response_model=list[AnalysisRecord])
def list_history(request: Request, limit: int | None = Query(None, ge=1, le=100)):
    return request.app.state.repo.list_saved(limit)


@router.get("/history/{id}", response_model=AnalysisRecord)
def get_history(request: Request, id: int):
    return _found(request.app.state.repo.get(id))


@router.post("/history/{id}/save", response_model=AnalysisRecord)
def save_history(request: Request, id: int):
    return _found(request.app.state.repo.mark_saved(id))


@router.delete("/history/{id}", status_code=204)
def delete_history(request: Request, id: int) -> Response:
    state = request.app.state
    filename = _found(state.repo.delete(id))
    (state.settings.upload_dir / filename).unlink(missing_ok=True)
    return Response(status_code=204)


@router.get("/images/{id}")
def get_image(request: Request, id: int) -> FileResponse:
    state = request.app.state
    path = state.settings.upload_dir / _found(state.repo.image_filename(id))
    if not path.is_file():
        raise ApiError("not_found")
    return FileResponse(path, media_type="image/jpeg")
