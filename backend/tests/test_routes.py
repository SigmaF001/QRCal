import pytest


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


@pytest.mark.xfail(strict=True, reason="history routes arrive in Task 5")
def test_api_error_shape(client):
    r = client.get("/api/history/999")
    assert r.status_code == 404
    assert r.json() == {"detail": {"code": "not_found", "message": "ไม่พบข้อมูลที่ต้องการ"}}
