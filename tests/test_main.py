from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_predict():
    assert client.get("/predict?x=1").json()["label"] == "positive"


def test_ask_reports_actual_model_counts(monkeypatch):
    import requests

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"response": "Bonjour", "eval_count": 3}

    def local_post(url, **kwargs):
        assert url == "http://ollama:11434/api/generate"
        assert kwargs["json"]["prompt"] == "test"
        return Response()

    monkeypatch.setattr(requests, "post", local_post)
    response = client.post("/ask", params={"prompt": "test"})
    assert response.status_code == 200
    assert response.json()["tokens"] == 3
    assert response.json()["latency_s"] >= 0


def test_ask_rejects_empty_prompt():
    assert client.post("/ask", params={"prompt": " "}).status_code == 422


def test_metrics_path_label_is_bounded():
    client.get("/chemin-inconnu-42")
    client.get("/health")
    metrics = client.get("/metrics/").text
    assert "chemin-inconnu-42" not in metrics
    assert 'path="/health"' in metrics
