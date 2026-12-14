from datetime import datetime, timedelta, timezone

from app.errors import ApiError


def _upload(client, data, name="food.jpg", ctype="image/jpeg"):
    return client.post("/api/analyze", files={"file": (name, data, ctype)})


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_api_error_shape(client):
    r = client.get("/api/history/999")
    assert r.status_code == 404
    assert r.json() == {"detail": {"code": "not_found", "message": "ไม่พบข้อมูลที่ต้องการ"}}


def test_analyze_success_creates_unsaved_record(make_client, sample, jpeg):
    client = make_client(sample)
    r = _upload(client, jpeg)
    assert r.status_code == 201
    body = r.json()
    assert body["saved"] is False and body["calories_kcal"] == 620
    assert body["food_name_th"] == "ข้าวกะเพราไก่ไข่ดาว"
    img = client.get(body["image_url"])
    assert img.status_code == 200 and img.headers["content-type"] == "image/jpeg"
    assert client.get("/api/history").json() == []


def test_not_food_returns_422_and_stores_nothing(make_client, sample, jpeg, settings):
    client = make_client(sample.model_copy(update={"is_food": False}))
    r = _upload(client, jpeg, name="cat.jpg")
    assert r.status_code == 422 and r.json()["detail"]["code"] == "not_food"
    assert list(settings.upload_dir.iterdir()) == []


def test_analyzer_error_passthrough(make_client, jpeg):
    client = make_client(ApiError("ai_unavailable"))
    r = _upload(client, jpeg)
    assert r.status_code == 503 and r.json()["detail"]["code"] == "ai_unavailable"


def test_invalid_file_400_without_calling_ai(make_client, sample):
    client = make_client(sample)
    r = _upload(client, b"%PDF-1.4 nope", name="x.jpg")
    assert r.status_code == 400 and r.json()["detail"]["code"] == "invalid_image"
    assert client.app.state.analyzer.calls == 0


def test_too_large_413(make_client, sample, settings):
    client = make_client(sample)
    r = _upload(client, b"x" * (settings.max_upload_bytes + 1))
    assert r.status_code == 413 and r.json()["detail"]["code"] == "file_too_large"


def test_missing_file_field_422(client):
    assert client.post("/api/analyze").status_code == 422


def test_save_list_get_delete_flow(make_client, sample, jpeg, settings):
    client = make_client(sample)
    rid = _upload(client, jpeg).json()["id"]
    assert client.post(f"/api/history/{rid}/save").json()["saved"] is True
    assert client.post(f"/api/history/{rid}/save").status_code == 200
    assert [x["id"] for x in client.get("/api/history?limit=3").json()] == [rid]
    assert client.get(f"/api/history/{rid}").json()["id"] == rid
    assert client.delete(f"/api/history/{rid}").status_code == 204
    assert list(settings.upload_dir.iterdir()) == []
    assert client.delete(f"/api/history/{rid}").status_code == 404
    assert client.get(f"/api/images/{rid}").status_code == 404
    assert client.post(f"/api/history/{rid}/save").status_code == 404


def test_history_limit_validated(client):
    assert client.get("/api/history?limit=0").status_code == 422
    assert client.get("/api/history?limit=101").status_code == 422


def test_startup_purges_stale_unsaved(make_client, sample, settings):
    from app.db import Repository

    repo = Repository(settings.db_path)
    stale = settings.upload_dir / "stale.jpg"
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    stale.write_bytes(b"x")
    old = repo.insert(sample, "stale.jpg", now=datetime.now(timezone.utc) - timedelta(hours=25))
    make_client(sample)
    assert repo.get(old) is None and not stale.exists()


def test_header_truncated_jpeg_is_400_not_500(make_client, sample, jpeg):
    client = make_client(sample)
    r = _upload(client, jpeg[:60])
    assert r.status_code == 400 and r.json()["detail"]["code"] == "invalid_image"
