# capstone-starter

Depot de depart du fil rouge (API FastAPI + CI + Docker + K8s + monitoring + infra + ml + agent).
Copier ce contenu dans le depot de l'equipe (TP 1). Les fichiers servent aussi de plan B.

## Démarrage local

Depuis la racine, créer l’environnement et tester le service.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
ruff check .
pytest -q
uvicorn app.main:app --port 8000
```

Dans un second terminal, exécuter `curl -fsS localhost:8000/health`.
