from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_predict():
    assert client.get("/predict?x=1").json()["label"] == "positive"


def test_metrics_path_label_is_bounded():
    client.get("/chemin-inconnu-42")
    client.get("/health")
    metrics = client.get("/metrics/").text
    assert "chemin-inconnu-42" not in metrics
    assert 'path="/health"' in metrics
