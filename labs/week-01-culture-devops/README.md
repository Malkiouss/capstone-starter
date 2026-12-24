# TP1 — Dépôt, Notion et environnement

## 1. Objectif

Créer le dépôt du fil rouge, organiser le travail dans un tableau Notion et disposer d'un environnement que chacun peut reproduire.

## 2. Ce qui existait déjà

- Le dépôt [Malkiouss/capstone-starter](https://github.com/Malkiouss/capstone-starter) avec l'API FastAPI et deux tests.
- Un `ROLES.md` qui contenait seulement le mot « ROLES » sur `main`, puis une première version ajoutée le 23 décembre.
- Pas de tableau Notion accessible.

## 3. Ce qui a été fait

| Étape de la fiche | Résultat |
|---|---|
| 1. Dépôt | conservé ; le nom demandé (`capstone-devops-NOMEQUIPE`) n'est pas respecté |
| 2. Starter | installé dans un venv Python 3.12, API testée |
| 3. Environnement | versions relevées ci-dessous (voie « local », sans Codespace) |
| 4. Notion | cinq cartes prêtes à importer : [backlog-notion.csv](backlog-notion.csv) |
| 5. Rôles | [ROLES.md](../../ROLES.md) : 4 rôles et une definition of done vérifiable |

**Choix à savoir défendre.** Le dépôt n'est pas renommé : cela changerait l'adresse de l'image GHCR et les liens des PR déjà rendues. C'est au propriétaire d'en décider.

## 4. Commandes pour reproduire

```sh
git clone https://github.com/Malkiouss/capstone-starter.git && cd capstone-starter
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python --version && git --version
ruff check . && pytest -q
uvicorn app.main:app --port 18001 &
curl -s localhost:18001/health
```

## 5. Sorties réelles (24 décembre 2026)

```text
Python 3.12.16
git version 2.50.1 (Apple Git-155)
All checks passed!
2 passed, 1 warning in 0.24s
{"status":"ok","service":"capstone-api","version":"1.0.0"} HTTP 200
```

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| `python3` lance la version 3.15 sur cette machine | appeler `python3.12` pour créer le venv |
| Un avertissement pytest vient du client de test Starlette | sans effet sur les tests, laissé visible |
| Pas d'accès à Notion | fichier CSV importable au lieu d'une capture inventée |

## 7. Réponses aux exercices

**1. Cloner et lancer l'API.** Fait, voir les sorties.

**2. Cinq user stories.** Elles sont dans le CSV, au format « En tant que… je veux… afin de… », avec un critère d'acceptation mesurable. Il reste à les importer.

**3. Definition of done.** Cinq conditions dans `ROLES.md`. Chacune se vérifie par oui ou non.

**4. Lead time de la première carte.** Non mesuré : il faut une vraie carte. Formule : date de passage à « Terminé » moins date de création. Attention, le lead time **DORA** est différent : il va du commit à la mise en production.

**5. Exercice IA.** L'IA (Claude) a proposé les cinq cartes. Vérification faite : chaque critère a été relié à une observation possible dans le projet (HTTP 200, PR rouge, rollback, alerte, ligne de journal). Première version corrigée : « connaître la disponibilité » était trop vague et devient « être alerté d'un taux d'erreur élevé », avec un seuil. La relecture par l'équipe, exigée par la fiche, reste à faire.

### Notions à connaître

- **Boucle DevOps** : planifier, coder, construire, tester, livrer, déployer, exploiter, observer, puis recommencer avec ce qu'on a appris.
- **Métriques DORA** : fréquence de déploiement et lead time (vitesse) ; taux d'échec des changements et temps de rétablissement (stabilité).
- **Scrum et Kanban** : Scrum découpe en sprints ; Kanban limite le travail en cours et rend les blocages visibles.
- **Architecture cible** : code → PR et CI → image GHCR → Kubernetes via Argo CD → Prometheus et Grafana → retour dans le backlog.

## 8. Livrables et barème (/20)

La fiche ne donne pas de points par critère ; aucune note n'est donc estimée.

- [x] Lien du dépôt
- [ ] Capture du tableau Notion — **humain**
- [ ] `ROLES.md` avec la definition of done — rédigé, **noms à compléter**
- [x] Qualité : étapes reproductibles, commits propres, aucun secret

## 9. Ce qu'il te reste à faire

1. Importer le CSV dans Notion, créer les 5 colonnes, faire la capture.
2. Écrire les noms dans `ROLES.md`.
3. Dater la première carte et calculer son lead time.

Détails : [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).
