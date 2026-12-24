# TP09 — Prometheus, Grafana et incident simulé

## 1. Objectif

Mesurer l'API en continu, être alerté quand elle échoue, puis expliquer l'incident dans un postmortem.

## 2. Ce qui existait déjà

- Sur `main` : `/metrics` et `/error` dans l'API, `monitoring/prometheus.yml` et `monitoring/alerts.yml` du starter. Prometheus et Grafana n'étaient pas dans Compose.
- Sur la branche `tp/09` : services Compose, tableau de bord provisionné et un premier incident le 23 décembre, sans capture d'écran.

## 3. Ce qui a été fait

| Changement | Raison |
|---|---|
| `alerts.yml` monté dans Prometheus et cité dans `rule_files` | sans les deux, la règle n'est jamais chargée |
| Label `path` = modèle de route, sinon `inconnu` | avant, chaque URL inventée créait une nouvelle série (forte cardinalité) |
| Gravité et description ajoutées à l'alerte | le message dit quoi et combien |
| Mot de passe Grafana lu dans une variable | `admin` reste acceptable en TP seulement |
| Incident rejoué avec du trafic normal en parallèle | mesurer une panne **partielle**, plus réaliste |

**Choix à savoir défendre : `for: 5m`.** L'alerte attend 5 minutes au-dessus du seuil. Un pic bref ne réveille personne, mais la détection prend au moins 5 minutes. C'est pourquoi la boucle de 200 requêtes de la fiche, qui dure quelques secondes, ne suffit pas à elle seule.

## 4. Commandes pour reproduire

```sh
docker compose up -d --build --wait
docker compose exec prometheus promtool check config /etc/prometheus/prometheus.yml

# Cible : http://localhost:9090/targets     Tableau : http://localhost:3000 (API capstone)

# Incident : 1 erreur par seconde pendant 7 minutes, avec du trafic normal
for i in $(seq 1 420); do
  curl -s -o /dev/null localhost:8000/health
  curl -s -o /dev/null "localhost:8000/predict?x=$i"
  curl -s -o /dev/null localhost:8000/error
  sleep 1
done

docker compose down
```

## 5. Sorties réelles (24 décembre 2026, heures UTC)

Cible : `capstone-api http://api:8000/metrics up`. Configuration validée par `promtool`, 1 règle trouvée.

![Tableau de bord pendant l'incident](evidence/grafana-incident.png)

Capture faite par un navigateur sans interface sur le vrai Grafana local. L'accès anonyme en lecture a été activé pour cette capture seulement ; il n'est pas dans le dépôt.

| SLI | Requête PromQL | Valeur pendant l'incident |
|---|---|---:|
| Trafic | `sum(rate(http_requests_total[1m]))` | 2,82 req/s |
| Erreurs | `sum(rate(http_requests_total{status=~"5.."}[1m])) / sum(rate(http_requests_total[1m]))` | 31,5 % |
| Latence p95 | `histogram_quantile(0.95, sum by (le)(rate(http_request_duration_seconds_bucket[1m])))` | 7,6 ms |

Relevé complet : [incident.txt](evidence/incident.txt).

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| Premier essai resté bloqué en `pending` | le Mac s'est mis en veille (journal `pmset`). Essai écarté, puis refait en entier avec `caffeinate` |
| `/chemin-inconnu-42` créait une série Prometheus | correction dans `app/main.py`, avec un test qui échoue sans elle |
| La fraction d'erreurs est vide avant l'incident | aucune série 5xx n'existe encore. Ce n'est pas une panne de collecte |
| Le script n'a pas noté la fin de l'alerte | heure relue dans l'historique de Prometheus |

## 7. Réponses aux exercices

**1. Cible UP.** Oui. On utilise `api:8000`, le nom du service Compose : dans le conteneur Prometheus, `localhost` désigne Prometheus lui-même.

**2. Trois requêtes PromQL.** Voir le tableau ci-dessus. `rate()` transforme un compteur qui ne fait que monter en vitesse par seconde.

**3. Panneau p95.** 95 % des requêtes sont plus rapides que cette valeur. Elle est estimée à partir des tranches de l'histogramme.

**4. Alerte déclenchée.** `inactive` → `pending` à 09:28:15 → `firing` vers 09:33:20.

**5. Exercice IA : résumé de logs.** Le modèle local `llama3.2:1b` a reçu le compte des lignes par route ([réponse brute](evidence/resume-ia.txt)).

| Point | Réponse de l'IA | Contrôle avec les métriques et le code | Verdict |
|---|---|---|---|
| Routes touchées | `/health`, `/predict`, `/error`, `/metrics` | seule `/error` renvoie des 500 | faux |
| Code 307 | « une erreur de format » | simple redirection de `/metrics` vers `/metrics/` | faux |
| Cause | « problème de stockage ou de transmission » | `/error` renvoie 500 volontairement | inventé |

Le résumé est rejeté. S'y fier aurait envoyé l'équipe chercher une panne de stockage inexistante. C'est un très petit modèle : cela ne juge pas tous les LLM, mais montre pourquoi on vérifie.

### SLO et budget d'erreur

Objectif proposé : **99 % de réponses sans 5xx sur 30 jours**, donc 1 % d'erreurs permises. À 31 % d'erreurs, le budget brûle environ 31 fois trop vite : à ce rythme, il serait épuisé en un jour environ. L'incident, long de 6 min 41 s, a consommé environ 0,5 % du budget mensuel, à trafic constant.

## Postmortem — erreurs 500 sur `/error`

**Résumé.** Le 24 décembre 2026, de 09:27:35 à 09:34:16 UTC, environ un tiers des réponses étaient des erreurs 500. Incident volontaire, sur une pile de TP sans utilisateur réel.

**Impact.** 361 réponses en erreur. `/health` et `/predict` ont continué à répondre 200.

| Heure (UTC) | Événement |
|---|---|
| 09:26:00 | trafic normal |
| 09:27:35 | début des erreurs, une par seconde |
| 09:28:15 | seuil de 5 % dépassé, alerte `pending` |
| ≈ 09:33:20 | alerte `firing` |
| 09:34:16 | arrêt des erreurs |
| ≈ 09:39:20 | alerte terminée, une fois la fenêtre de 5 minutes vidée |

**Cause.** Appels répétés à `/error`, route de test qui lève toujours une erreur 500.

**Détection.** Environ 5 min 45 s après le début : dépassement du seuil, puis attente `for: 5m`.

**Ce qui a bien marché.** L'alerte s'est déclenchée, et le détail par route désigne `/error` directement.

**Ce qui a mal marché.** `/health` est resté vert : une sonde de santé seule n'aurait rien vu. Aucun canal de notification n'est branché.

**Actions proposées** (responsable et date à fixer par l'équipe) :

1. Ajouter une alerte rapide pour les fortes hausses, par exemple plus de 20 % pendant 1 minute.
2. Brancher Alertmanager sur un canal de l'équipe.
3. Retirer `/error` hors environnement de TP.

## 8. Livrables et barème (/20)

La fiche ne donne pas de points par critère ; aucune note n'est estimée.

- [x] Capture du tableau de bord
- [x] Fichier `alerts.yml`
- [x] Postmortem (1 page)
- [x] Qualité : étapes reproductibles, aucun secret

## 9. Ce qu'il te reste à faire

1. Relire le postmortem, et attribuer un responsable et une date à chaque action.
2. Savoir expliquer `rate`, `for: 5m` et le budget d'erreur.
3. Demander la relecture de la PR.
