# Rapport final — DevOps et IA, Master IS2IA, ESISA

Fait le 24 décembre 2026. Le travail technique des 12 TP est terminé **en local**. Les 12 branches sont publiées. Il reste à faire relire le travail et à fournir des preuves humaines : voir [TODO-HUMAIN](TODO-HUMAIN.md).

## 1. À retenir

- 12 branches `tp/01` à `tp/12`, chacune construite sur la précédente. `main` n'a pas été modifiée.
- Les 12 demandes de fusion sont ouvertes sur Malkiouss/capstone-starter (PR #12 à #23). Chaque branche se base sur la précédente, à partir de main.
- GitHub Actions a enregistré les contrôles CI, Security et Model quality. Les résultats des contrôles sont consultables dans chaque PR.
- Le déploiement reste local (kind, LocalStack). Rien n'a été créé dans un cloud payant.

## 2. Résultat par TP

| TP | Résultat vérifié | Reste humain |
|---|---|---|
| [01 Culture DevOps](../labs/week-01-culture-devops/README.md) | API et tests OK, 5 stories prêtes à importer, definition of done | Notion, noms des rôles, lead time |
| [02 Git et GitHub](../labs/week-02-git-github/README.md) | conflit, rebase, bisect et revert rejoués ; protection de `main` lue par l'API | capture des règles, revue croisée |
| [03 CI](../labs/week-03-ci-github-actions/README.md) | matrice Python 3.11 et 3.12 ; vrai effet du cache mesuré | captures des runs rouge et vert |
| [04 Docker](../labs/week-04-docker/README.md) | image sans root, Compose `healthy`, tailles comparées | captures Compose et GHCR |
| [05 Kubernetes 1](../labs/week-05-kubernetes-1/README.md) | 2 pods, panne d'image diagnostiquée, retour arrière | capture des pods |
| [06 Kubernetes 2](../labs/week-06-kubernetes-2/README.md) | HPA de 2 à 4 pods, sonde cassée puis réparée, chart Helm | capture du HPA |
| [07 Terraform](../labs/week-07-terraform/README.md) | création, drift détecté, destruction, backend distant lu | aucun |
| [08 Cloud et coûts](../labs/week-08-cloud-iam-finops/README.md) | bucket, politique IAM et tags obligatoires ; 36,92 contre 112,52 USD par mois | export du calculateur AWS |
| [09 Observabilité](../labs/week-09-observability/README.md) | alerte déclenchée puis résolue, capture Grafana, postmortem | responsables et dates des actions |
| [10 DevSecOps et GitOps](../labs/week-10-devsecops-gitops/README.md) | 53 alertes HIGH → 0 ; blocage démontré ; Argo CD ramène 5 pods à 2 | artefact SBOM, capture Synced, changement par PR |
| [11 MLOps et LLMOps](../labs/week-11-mlops-llmops/README.md) | LLM local dans kind ; médiane de 18,3 s à 2,3 s | run GitHub du modèle |
| [12 Agent](../labs/week-12-agentic-devops/README.md) | pod en échec diagnostiqué, injection sans effet, 5 attaques sur 5 refusées | accord au clavier, soutenance |

## 3. Solutions de remplacement utilisées

| TP | Remplacement | Raison |
|---|---|---|
| 07, 08 | OpenTofu au lieu de Terraform | Terraform absent ; la fiche du TP7 l'accepte |
| 08 | LocalStack 4.12.0 | la version actuelle exige un jeton. Le respect des droits IAM n'y a pas été testé |
| 10 | Argo CD démontré sur `main` publique | la branche du TP10 était encore locale lors de la démonstration |
| 11 | aucun Plan B nécessaire | Ollama fonctionne ; les mesures Iris du 23 décembre sont conservées |
| 12 | **Plan B** : agent à règles fixes, sans LLM | prévu par la fiche |

## 4. Les pièges, et ce qui a été fait

| Piège | Réponse |
|---|---|
| TP3 : la matrice change le nom des contrôles | noms exacts vérifiés dans la protection de `main` |
| TP4 : nom GHCR en minuscules | image publiée en minuscules, vérifiée (HTTP 200) |
| TP5 à 12 : namespaces | application dans `capstone`, Terraform dans `capstone-tp07`, démo Argo CD dans `capstone-gitops-demo` |
| TP7 : `destroy` supprimerait l'application | une règle refuse le nom `capstone` |
| TP9 : alerte non chargée | fichier monté et cité dans `rule_files` |
| TP10 : HPA contre Argo CD | pas de `replicas` dans Git, et `ignoreDifferences` |
| TP12 : agent trop puissant | lecture seule, plus un redémarrage soumis à un accord au clavier |

## 5. Vérifications finales

- Ruff et pytest sur **chacune** des 12 branches : aucun échec. Sur `tp/12` : 20 tests passés.
- `actionlint`, `helm lint`, `tofu validate` et `docker compose config` : OK.
- Manifestes acceptés par le cluster (`kubectl apply -k k8s --dry-run=server`).
- Gitleaks sur toutes les branches : aucun secret trouvé. Trivy sur les configurations : aucune alerte HIGH ou CRITICAL, hors l'exception écrite `AWS-0132`.

## 6. Questions probables à l'oral

1. **Pourquoi pas de `replicas` dans le déploiement ?** Le HPA décide du nombre de pods. Deux chefs se contrediraient.
2. **Pourquoi Alpine ?** Debian n'avait pas de correctif pour les 53 alertes. Alpine a moins de composants, donc moins de failles.
3. **Pourquoi l'alerte attend-elle 5 minutes ?** Pour ignorer les pics brefs. En échange, on détecte plus tard.
4. **Pourquoi le LLM était-il lent ?** Il utilisait plus de threads que les 2 CPU autorisés.
5. **Que se passe-t-il si un log contient un ordre ?** Rien : l'agent l'affiche sans l'interpréter, et Kubernetes refuserait la suppression.

## 7. Vérifications complémentaires du 24 décembre

- Les 20 tests et Ruff passent. Gitleaks ne détecte aucun secret dans les changements.
- Docker Compose a confirmé la santé de PostgreSQL et de l’API. La pile de test a été arrêtée.
- Sur kind, le HPA est passé de 3 à 4 réplicas. Le pod de charge a été supprimé.
- Lors de l’essai initial, Argo CD a synchronisé capstone-demo. La branche du TP10 manquait alors pour capstone. Elle est désormais publiée.
- GitHub confirme l’échec du run 44573636273 puis la réussite du run 44573831059.

## 8. État de la machine lors du bilan initial

- Docker Desktop est démarré. Dans kind tournent l'application, Ollama et Argo CD.
- Les piles et namespaces créés pour les essais sont supprimés. Les conteneurs et images d'avant ce travail sont conservés, mais `capstone-api:0.1` et `capstone-api:0.3` ont été reconstruites sous le même nom.
- Tes modifications non commitées sont dans `git stash list`. L'ancien état des branches est sous `refs/backup/2026-12-24/`.
