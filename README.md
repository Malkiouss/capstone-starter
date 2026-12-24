# capstone-starter — fil rouge DevOps et IA

[Rapport final (PDF)](output/pdf/RAPPORT-FINAL.pdf) · [Preuves de validation](output/evidence/)

API FastAPI qui sert de support aux 12 TP du cours « DevOps et IA » (Master IS2IA, ESISA) : Git, CI, Docker, Kubernetes, Terraform, cloud, observabilité, sécurité, MLOps et agent.

## Démarrage local

Prérequis : Python 3.12 et Git.

```sh
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
ruff check . && pytest -q
uvicorn app.main:app --reload
```

Dans un second terminal : `curl -s localhost:8000/health`.

## Organisation

| Dossier | Contenu | TP |
|---|---|---|
| `app/`, `tests/` | API et tests | 1, 3 |
| `.github/` | CI, sécurité, modèle de PR, CODEOWNERS | 2, 3, 10, 11 |
| `Dockerfile`, `docker-compose.yml` | conteneurs | 4, 9 |
| `k8s/`, `capstone-chart/` | manifestes et chart Helm | 5, 6, 11, 12 |
| `infra/`, `infra-aws/` | Terraform local et LocalStack | 7, 8 |
| `monitoring/` | Prometheus, alertes, Grafana | 9 |
| `argocd/` | GitOps | 10 |
| `ml/`, `data/` | MLflow, DVC, mesures | 11 |
| `agent/` | agent d'exploitation | 12 |
| `labs/week-XX-…/` | un rapport par TP | tous |
| `docs/` | fiches, audit, tâches humaines, rapport final | tous |

Certains dossiers n'apparaissent qu'à partir de la branche du TP correspondant.

Rôles et definition of done : [ROLES.md](ROLES.md). État des lieux : [docs/AUDIT.md](docs/AUDIT.md). Actions restantes : [docs/TODO-HUMAIN.md](docs/TODO-HUMAIN.md).
