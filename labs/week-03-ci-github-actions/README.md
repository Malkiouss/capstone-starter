# TP3 — Premier pipeline CI

## 1. Objectif

Lancer automatiquement le lint et les tests à chaque pull request, avec cache et rapport de tests, et empêcher la fusion si un contrôle échoue.

## 2. Ce qui existait déjà

Travail de novembre, conservé dans [rapport-initial.md](rapport-initial.md) : workflow principal, workflow réutilisable, matrice Python 3.11/3.12, run rouge volontaire puis corrigé. Tout cela est correct et gardé.

## 3. Ce qui a été fait

| Changement | Raison |
|---|---|
| `fail-fast: false` sur la matrice | dans le run rouge `44573636273`, l'échec en 3.11 a **annulé** le job 3.12 : on ne savait pas si 3.12 marchait |
| `permissions: contents: read` par défaut | le jeton de la CI n'a que la lecture ; seul le job `build` peut écrire dans GHCR |
| Analyse du cache refaite | la conclusion du rapport initial était fausse, voir §7 |
| Checks requis vérifiés | les deux noms exacts sont bien exigés sur `main` |

**Piège de la matrice.** La fiche demande d'exiger le check `test`. Avec une matrice et un workflow réutilisable, ce nom n'existe plus. Les vrais noms sont `test (3.11) / lint-test` et `test (3.12) / lint-test`. Exiger `test` bloquerait toutes les PR sur un check jamais reçu. Les modifications ci-dessus ne changent pas ces noms.

## 4. Commandes pour reproduire

```sh
actionlint .github/workflows/*.yml
ruff check . && pytest -q --junitxml=report.xml

# Checks requis et durées, sans compte
R=https://api.github.com/repos/Malkiouss/capstone-starter
curl -s $R/branches/main
curl -s $R/actions/runs/44573831059/jobs
```

## 5. Sorties réelles

```text
$ actionlint .github/workflows/*.yml ; echo $?
0
$ ruff check .
All checks passed!
```

| Run | Conclusion | Rôle |
|---|---|---|
| [44573334408](https://github.com/Malkiouss/capstone-starter/actions/runs/44573334408) | success | première exécution de la matrice (PR 6) |
| [44573636273](https://github.com/Malkiouss/capstone-starter/actions/runs/44573636273) | **failure** | test cassé volontairement (PR 7) |
| [44573831059](https://github.com/Malkiouss/capstone-starter/actions/runs/44573831059) | success | test corrigé (PR 7) |
| [50093338889](https://github.com/Malkiouss/capstone-starter/actions/runs/50093338889) | success | dernier run de `main` |

La version modifiée du workflow a été validée avec actionlint, mais **pas encore exécutée sur GitHub**, faute de droit de push.

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| Job 3.12 `cancelled` dans le run rouge | `fail-fast: false` |
| Versions des actions : la CI utilise checkout v4 et setup-python v5, les versions actuelles sont v7 | versions gardées, car elles fonctionnent et une montée majeure ne peut pas être testée sans push. À faire dans une PR séparée |
| Droits administrateur nécessaires pour les logs et réglages | lecture par l'API publique uniquement |

Versions relevées le 24 décembre 2026 : checkout v7.0.1, setup-python v7.1.0, upload-artifact v7.0.2, login-action v4.8.0, build-push-action v7.4.0. Elles tournent sur Node 24, alors que checkout v4 et setup-python v5 tournent sur Node 20.

## 7. Réponses aux exercices

**1. Faire échouer un test.** `assert r.status_code == 418` dans la PR 7. Log : `assert 200 == 418`. Corrigé dans le commit suivant.

**2. Matrice 3.11 et 3.12.** Dans `ci.yml`. Chaque version produit son artefact `test-report-<version>`.

**3. Gain du cache.** Durées complètes : [evidence/durees-ci.md](evidence/durees-ci.md).

| Python 3.12 | Set up Python | Install dependencies | Job |
|---|---:|---:|---:|
| Avant (44573334408) | 15 s | 7 s | 30 s |
| Après (44573831059) | 2 s | 6 s | 15 s |

Le job est deux fois plus court, mais **pas grâce au cache pip**. Le cache pip agit sur « Install dependencies », qui passe seulement de 7 à 6 s. Sur l'ensemble des runs, cette étape varie de 4 à 12 s sans tendance. Les 13 s gagnées sont dans « Set up Python 3.12 », probablement le téléchargement de Python lors du premier run ; Python 3.11, déjà présent sur la machine, avait mis 0 s. Conclusion : avec peu de dépendances, le gain du cache pip est inférieur au bruit de mesure.

**4. Workflow réutilisable.** `ci.yml` appelle `lint-test.yml` (`workflow_call`) avec la version de Python en paramètre : la logique n'est écrite qu'une fois.

**5. Exercice IA.** Log rouge donné à l'IA. Réponse : le test attend 418 alors que l'API renvoie 200, il faut rétablir 200. Contrôle : diagnostic comparé au diff de la PR 7, puis correction confirmée par le run vert. Réponse juste. À l'inverse, l'explication du cache rédigée au départ était plausible et fausse : seule la lecture des durées par étape l'a montré.

**Comparaison rapide.** GitHub Actions : intégré au dépôt, rien à installer. GitLab CI : équivalent si le code est sur GitLab. Jenkins : très flexible, mais serveur et plugins à maintenir soi-même.

**Intégration, livraison, déploiement continus.** Intégration : chaque changement est testé. Livraison : une version prête est produite, la mise en production reste manuelle. Déploiement : la mise en production est automatique.

## 8. Livrables et barème (/20)

- [x] Lien du run CI vert : [44573831059](https://github.com/Malkiouss/capstone-starter/actions/runs/44573831059)
- [ ] Capture d'un run rouge puis corrigé — liens vérifiés, **captures humaines**
- [x] Temps avant/après cache, avec analyse corrigée
- [x] Qualité : étapes reproductibles, commits propres, aucun secret

## 9. Ce qu'il te reste à faire

1. Capturer les runs `44573636273` (rouge) et `44573831059` (vert).
2. Après publication de la branche, vérifier que les deux checks sont verts.
