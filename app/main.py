import os
import time

from fastapi import FastAPI, HTTPException, Request
from prometheus_client import Counter, Histogram, make_asgi_app

app = FastAPI(title="capstone-api")
REQS = Counter("http_requests_total", "Requetes HTTP", ["method", "path", "status"])
LAT = Histogram("http_request_duration_seconds", "Latence HTTP", ["path"])


@app.middleware("http")
async def metrics_mw(request: Request, call_next):
    t0 = time.time()
    resp = await call_next(request)
    # Modèle de route et non URL brute : la cardinalité des métriques reste bornée.
    path = getattr(request.scope.get("route"), "path", "inconnu")
    REQS.labels(request.method, path, str(resp.status_code)).inc()
    LAT.labels(path).observe(time.time() - t0)
    return resp


@app.get("/health")
def health():
    return {"status": "ok", "service": "capstone-api", "version": "1.0.0"}


@app.get("/ready")
def ready():
    return {"ready": True, "stage": os.getenv("APP_STAGE", "local")}


@app.get("/predict")
def predict(x: float = 0.0):
    return {"input": x, "label": "positive" if x >= 0 else "negative"}


@app.get("/error")
def error():
    raise HTTPException(status_code=500, detail="erreur simulee (TP 9)")


app.mount("/metrics", make_asgi_app())


@app.post("/ask")
def ask(prompt: str):
    import requests

    if not prompt.strip() or len(prompt) > 2000:
        raise HTTPException(422, "Prompt vide ou trop long")
    start = time.perf_counter()
    try:
        response = requests.post(
            "http://ollama:11434/api/generate",
            json={"model": "llama3.2:1b", "prompt": prompt, "stream": False,
                  "options": {"num_predict": 32, "num_ctx": 1024,
                              # Égal à la limite CPU du pod Ollama ; 0 = choix automatique d'Ollama.
                              "num_thread": int(os.getenv("OLLAMA_NUM_THREAD", "2"))}},
            timeout=(3, 120),
        )
        response.raise_for_status()
        result = response.json()
        return {"answer": result["response"], "tokens": result["eval_count"],
                "latency_s": time.perf_counter() - start}
    except (requests.RequestException, ValueError, KeyError) as exc:
        raise HTTPException(503, "Modèle local indisponible") from exc
