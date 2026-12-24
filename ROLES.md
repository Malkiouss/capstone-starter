# Rôles et definition of done

## Les 4 rôles

| Rôle | Titulaire | Responsabilité |
|---|---|---|
| Produit (Product Owner) | _à compléter par l'équipe_ | Prioriser les cartes, accepter ou refuser le résultat |
| Développement (Dev Lead) | _à compléter par l'équipe_ | Routes et tests de l'API, dossier `app/` |
| Exploitation (Ops Lead) | _à compléter par l'équipe_ | Déploiement et supervision, dossiers `k8s/`, `infra/`, `monitoring/` |
| Qualité et sécurité | _à compléter par l'équipe_ | Relire les PR, trier les alertes, vérifier les preuves |

Les rôles tournent à chaque sprint pour que chacun sache défendre tout le projet.

## Definition of done

Une carte passe à « Terminé » quand **toutes** ces conditions sont vraies :

1. `ruff check .` et `pytest -q` passent, et la CI est verte sur la PR.
2. Un autre membre de l'équipe a relu et approuvé la PR.
3. Le rapport du TP (`labs/week-XX-.../README.md`) correspond à ce qui a réellement été exécuté.
4. Aucun secret, `.env`, jeton ou `tfstate` n'est commité.
5. Le lien de la PR et la preuve sont sur la carte Notion.
