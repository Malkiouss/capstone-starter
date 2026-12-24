# Ce qui reste à faire par l'équipe

Ces actions demandent un compte, une décision ou une présence humaine. Rien n'a été simulé.

## 1. Publication et revue

Les 12 branches ont été publiées sans les fiches de cours. [Les PR #12 à #23](https://github.com/Malkiouss/capstone-starter/pulls) sont ouvertes. La première cible main et chaque PR suivante cible la branche précédente.

1. Vérifier les résultats des contrôles CI, Security et Model quality dans GitHub Actions.
2. Faire relire chaque PR par un membre de l’équipe. Avant chaque fusion, vérifier que la branche cible est bien main après intégration de la précédente. Conserver les commits avec « Create a merge commit ».

## 2. Décisions à prendre

- **PDF du cours** : les fiches restent hors du dépôt public. Obtenir l’accord de l’enseignant avant toute diffusion.
- **PR 11** : son contenu est repris dans `tp/05`. La fermer si l'équipe est d'accord.
- **Argo CD** : après la fusion du TP10, mettre `targetRevision: main` dans `argocd/application.yaml`.

## 3. Actions par TP

| TP | À faire |
|---|---|
| 01 | Importer `labs/week-01-culture-devops/backlog-notion.csv` dans Notion, créer les 5 colonnes, faire la capture. Écrire les noms dans `ROLES.md`. Calculer le lead time de la première carte |
| 02 | Capturer Settings → Branches et vérifier : PR obligatoire, 1 approbation, conversations résolues. Obtenir une revue d'une autre équipe. Compléter `CODEOWNERS` |
| 03 | Capturer les runs `44573636273` (rouge) et `44573831059` (vert) |
| 04 | Capturer `docker compose ps` avec les services `healthy`, et la page du paquet GHCR |
| 05 | Capturer `kubectl -n capstone get pods` |
| 06 | Relancer la charge et capturer `kubectl get hpa` avec 4 pods |
| 07 | Rien à fournir. Savoir lire un plan et expliquer `capstone-tp07` |
| 08 | Refaire l'architecture A dans [calculator.aws](https://calculator.aws), comparer à 36,92 USD par mois, joindre l'export |
| 09 | Relire le postmortem, donner un responsable et une date à chaque action |
| 10 | Télécharger l'artefact SBOM. Capturer `capstone-demo` et `capstone` en `Synced`. Changer `minReplicas` par une vraie PR, puis l'annuler avec `git revert` |
| 11 | Vérifier que `Model quality` est vert sur GitHub |
| 12 | Lancer l'agent et donner soi-même l'accord au clavier. Répéter la soutenance |

Pour ouvrir Argo CD :

```sh
kubectl -n argocd port-forward svc/argocd-server 8443:443
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d
```

Adresse : https://localhost:8443, utilisateur `admin`. Changer ce mot de passe et ne pas le montrer sur une capture.

## 4. À savoir

- Les fiches demandent de chronométrer les étapes. Ces durées n'ont pas été mesurées.
- Tes modifications non commitées du 24 décembre sont gardées dans `git stash list`. Leur contenu utile est repris dans les branches. L'état des branches avant ce travail est sous `refs/backup/2026-12-24/`.
