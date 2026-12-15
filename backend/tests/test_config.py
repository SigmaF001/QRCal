from app.config import load_settings


def test_onnx_threads_from_env(monkeypatch):
    monkeypatch.setenv("QRCAL_ONNX_THREADS", "1")
    assert load_settings().onnx_threads == 1


def test_onnx_threads_default_is_auto(monkeypatch):
    monkeypatch.delenv("QRCAL_ONNX_THREADS", raising=False)
    assert load_settings().onnx_threads == 0
