# TP09 · Observer une dégradation HTTP

L’API exposait déjà compteur, histogramme et route /error. Prometheus disposait d’une règle HighErrorRate. Compose monte maintenant les deux fichiers au même emplacement dans le conteneur. Grafana charge la source et trois panneaux depuis monitoring/grafana.

```sh
docker compose -p capstone-labs-dec23 up -d --build
curl -fsS http://localhost:9090/api/v1/targets
curl -fsS http://localhost:9090/api/v1/rules
```

Les requêtes PromQL figurent dans monitoring/grafana/dashboards/api.json. Le trafic mesure des requêtes/seconde, la fraction d’erreurs divise les 5xx par le trafic, et le p95 agrège les buckets par borne avant de calculer le quantile. Objectif proposé : 99 % de réponses hors 5xx sur 30 jours, soit 1 % des requêtes comme budget d’erreur. L’alerte demande plus de 5 % pendant cinq minutes. Une rafale isolée risque de sortir de la fenêtre avant le passage à firing.

## Postmortem de l’incident local du 23 décembre

**Impact.** Le générateur a appelé la route /error à intervalles de six secondes. Les requêtes à cette route ont reçu HTTP 500. Pendant la même période, les healthchecks ont reçu HTTP 200. La dégradation observée concerne la proportion de réponses en erreur. Aucun trafic utilisateur réel sur cette pile de TP.

**Détection.** La cible capstone-api était up dans /api/v1/targets. promtool check config a validé le fichier principal et une règle. À 20:03:15 UTC, HighErrorRate a commencé sa période active. Lors de l’évaluation de 20:09:15 UTC, Prometheus a renvoyé firing et une fraction de 0,4946, au-dessus du seuil 0,05. Le délai inclut la période for et la cadence d’évaluation. Grafana a retourné les trois panneaux attendus via son API.

**Diagnostic.** Le résumé IA propose une panne partielle par route. Les lignes réelles « GET /error HTTP/1.1 500 Internal Server Error » et « GET /health HTTP/1.1 200 OK » ainsi que le code de /error confirment l’explication. Les métriques seules ne permettent pas d’attribuer l’incident à PostgreSQL.

**Rétablissement et suite.** Le générateur s’arrête à la première observation de firing. Vérifier que le taux décroît une fois la fenêtre de cinq minutes renouvelée. Pour la démonstration, maintenir la charge assez longtemps, noter les timestamps Prometheus en UTC et photographier les panneaux sur la même plage.

## Livrables du barème sur 20

La fiche énumère quatre critères sans attribuer de points par critère. Les cases ouvertes indiquent la preuve restante.

- [ ] Capture du tableau de bord. Joindre la capture du tableau provisionné.
- [x] Fichier alerts.yml. Règle chargée et évaluée.
- [x] Postmortem (1 page). Postmortem et horodatages dans ce rapport.
- [x] Qualite : etapes reproductibles (README), commits propres, aucun secret. Trois panneaux et source contrôlés.

Les actions de l’équipe sont regroupées dans [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).
