# TP4 — Dockerfile, Compose et GHCR

## 1. Objectif

Mettre l'API dans une image légère et sûre, la lancer avec une base PostgreSQL, et publier l'image automatiquement depuis la CI.

## 2. Ce qui existait déjà

Travail de novembre, conservé dans [rapport-initial.md](rapport-initial.md) : Dockerfile multi-stage, utilisateur non-root, HEALTHCHECK, Compose et job `build` vers GHCR. Tout fonctionne et est gardé.

## 3. Ce qui a été fait

| Changement | Raison |
|---|---|
| `.dockerignore` en liste blanche | l'ancien excluait `.git` et `.env`, mais laissait passer `infra/terraform.tfstate` et les providers Terraform (702 Mo sur ma machine : 52 + 650) |
| Tailles mesurées à nouveau | le rapport initial donnait 164 Mo et 240 Mo pour la même image, et la comparait à une base différente |
| Build, Compose et base rejoués | [sortie complète](evidence/docker-et-compose.txt) |

**Choix à savoir défendre.** En liste blanche, un nouveau fichier sensible est exclu par défaut. En liste noire, il faut penser à l'ajouter.

## 4. Commandes pour reproduire

```sh
docker build -t capstone-api:0.1 .
docker run --rm capstone-api:0.1 id
docker history capstone-api:0.1
docker build -t capstone-api:tp04-baseline -f labs/week-04-docker/evidence/Dockerfile.baseline .
docker image inspect --format '{{.RepoTags}} {{.Size}}' capstone-api:0.1 capstone-api:tp04-baseline

docker compose -p capstone-tp04 up -d --build --wait
docker compose -p capstone-tp04 ps
curl -s localhost:8000/health
docker compose -p capstone-tp04 down -v
```

`down -v` efface aussi les données de la base : à réserver au TP.

## 5. Sorties réelles (24 décembre 2026, arm64)

```text
$ docker run --rm capstone-api:0.1 id
uid=1000(appuser) gid=1000(appuser) groups=1000(appuser)

$ docker compose ps
NAME                  IMAGE                SERVICE   STATUS
capstone-tp04-api-1   capstone-tp04-api    api       Up 5 seconds (healthy)
capstone-tp04-db-1    postgres:16-alpine   db        Up 11 seconds (healthy)

$ curl -s localhost:8000/health
{"status":"ok","service":"capstone-api","version":"1.0.0"}
```

(Colonnes de `ps` raccourcies ; version complète dans le fichier de preuve.)

### Comparaison de tailles

Même base `python:3.12-slim`, mêmes dépendances, même machine :

| Image | Taille compressée | Taille sur disque |
|---|---:|---:|
| Une seule étape, cache pip gardé | 74,6 Mo | 309 Mo |
| Multi-stage (projet) | **57,3 Mo** | **266 Mo** |
| Écart | −23 % | −14 % |

Le chiffre de 1,71 Go du rapport initial venait d'une autre base (`python:3.12` complète). L'essentiel de ce gain-là vient du choix de `slim`, pas du multi-stage.

### Publication GHCR

Job `build` vert dans le run [45858054832](https://github.com/Malkiouss/capstone-starter/actions/runs/45858054832). Le manifeste `ghcr.io/malkiouss/capstone-starter:main` répond HTTP 200 sans compte : l'image est publique.

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| Nom d'image GHCR : la fiche utilise `${{ github.repository }}`, qui contient le « M » majuscule de `Malkiouss`, et GHCR refuse les majuscules | nom écrit en minuscules dans `ci.yml` |
| Docker affiche deux tailles différentes | « content size » = compressé (téléchargement) ; « disk usage » = décompressé. Toujours comparer la même colonne |
| L'API démarre avant la base | `depends_on` avec `condition: service_healthy` |

**Limite connue.** La base démarre et répond, mais l'API ne lit pas encore `DATABASE_URL` : aucun endpoint n'utilise PostgreSQL. La fiche demande de lancer les deux services, pas d'écrire dans la base.

## 7. Réponses aux exercices

**1. Réduire la taille.** Base `slim`, multi-stage, `--no-cache-dir`. Une base Alpine réduit encore, voir TP10.

**2. `.dockerignore`.** Liste blanche : `requirements.txt` et `app/` seulement. Le contexte envoyé au moteur fait 1,28 ko (fichiers modifiés depuis le dernier build).

**3. HEALTHCHECK.** Appel de `/health` avec Python, car `curl` est absent de l'image. État `healthy` observé. Kubernetes ignore ce HEALTHCHECK et utilise ses propres sondes (TP6).

**4. Non-root.** `USER appuser`, uid 1000. Si l'API est piratée, l'attaquant n'est pas administrateur du conteneur.

**5. Exercice IA.** Quatre suggestions de l'IA : deux acceptées (variables Python, UID fixe), deux rejetées (`/root/.local`, nettoyage apt inutile car aucun `apt` n'est lancé). Contrôle par un build puis `id`. Revue complémentaire du 24 décembre : l'IA a signalé l'état Terraform dans le contexte de build ; correction vérifiée par un nouveau build et un test de `/health`.

**Vocabulaire.** Image : modèle figé. Conteneur : image en cours d'exécution. Couche : résultat d'une instruction, réutilisable en cache. Registre : dépôt d'images (GHCR).

## 8. Livrables et barème (/20)

- [x] Image et workflow dans le dépôt
- [ ] `docker compose up` fonctionnel — sortie jointe, **capture d'écran humaine**
- [x] Comparaison de tailles
- [x] Qualité : mots de passe de TP signalés, aucun secret dans une couche

## 9. Ce qu'il te reste à faire

1. Capturer `docker compose ps` avec les deux services `healthy`.
2. Capturer la page du paquet GHCR.
