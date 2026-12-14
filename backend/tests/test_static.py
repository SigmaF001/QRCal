"""Serving the built frontend (single-service deploy, e.g. Hugging Face Spaces)."""
from dataclasses import replace

from fastapi.testclient import TestClient

from app.main import create_app


def make_static(tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>QRCal</title>", encoding="utf-8")
    (dist / "assets" / "app.js").write_text("console.log('qrcal')", encoding="utf-8")
    (dist / "favicon.svg").write_text("<svg/>", encoding="utf-8")
    return dist


def static_client(settings, tmp_path):
    app = create_app(replace(settings, static_dir=make_static(tmp_path)), analyzer=object())
    return TestClient(app)


def test_serves_index_at_root(settings, tmp_path):
    r = static_client(settings, tmp_path).get("/")
    assert r.status_code == 200
    assert "QRCal" in r.text


def test_serves_static_files(settings, tmp_path):
    c = static_client(settings, tmp_path)
    assert c.get("/assets/app.js").text == "console.log('qrcal')"
    assert c.get("/favicon.svg").status_code == 200


def test_spa_routes_fall_back_to_index(settings, tmp_path):
    c = static_client(settings, tmp_path)
    for path in ("/analyze", "/history", "/history/12", "/about"):
        r = c.get(path)
        assert r.status_code == 200, path
        assert "QRCal" in r.text


def test_unknown_api_path_stays_json_404(settings, tmp_path):
    r = static_client(settings, tmp_path).get("/api/nope")
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/json")


def test_api_still_works_with_static(settings, tmp_path):
    assert static_client(settings, tmp_path).get("/api/health").json() == {"status": "ok"}


def test_path_traversal_does_not_escape_dist(settings, tmp_path):
    (tmp_path / "secret.txt").write_text("top secret", encoding="utf-8")
    r = static_client(settings, tmp_path).get("/..%2Fsecret.txt")
    assert "top secret" not in r.text


def test_no_static_dir_means_no_frontend_routes(client):
    assert client.get("/").status_code == 404
