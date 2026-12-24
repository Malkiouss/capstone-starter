# Audit du fil rouge — 12 TP

Audit refait le 24 décembre 2026, avant toute modification du jour. Il remplace la version du 23 décembre (toujours dans l'historique Git, commit `dcce7b9`).

- Colonne **main** : ce que contient `origin/main` (`95a8658`), c'est-à-dire le travail déjà fusionné.
- Colonne **24/12** : ce que j'ai trouvé sur les branches locales `tp/01` à `tp/12`, vérifié et non supposé.
- Statuts : **DONE** (preuve citée), **PARTIAL**, **MISSING**, **NEEDS A HUMAN**.

## 1. Outils disponibles sur la machine

| Outil | Résultat | Conséquence |
|---|---|---|
| git | 2.50.1 | OK |
| gh | installé, **non connecté** (`You are not logged into any GitHub hosts`) | pas d'action GitHub ; lecture par l'API publique |
| Python 3.12 | 3.12.16 (`python3` pointe sur 3.15.2) | utiliser `python3.12` ou `.venv` |
| Docker | client et moteur 29.7.2, VM de 4 Go, 8 CPU ; moteur éteint au départ, démarré pour l'audit | mémoire juste pour TP10 + TP11 |
| kind / kubectl / helm | 0.33.0 / 1.36.1 / 4.3.3 | cluster `devops` présent, nœud v1.37.0 Ready |
| terraform | **absent** ; OpenTofu 1.13.13 présent | accepté par la fiche TP7 (« Terraform ou OpenTofu ») |
| AWS CLI | 2.42.3 | utilisé uniquement contre LocalStack |
| trivy, gitleaks, syft, actionlint | présents | contrôles TP3 et TP10 faisables en local |

## 2. État de GitHub (API publique)

| Point | Constat |
|---|---|
| Dépôt | `Malkiouss/capstone-starter`, public, compte personnel |
| PR | 11 au total : 1 à 6 et 8 à 10 fusionnées, 7 fermée sans fusion (essai rouge), **11 ouverte** (`feat/tp5-kubernetes`) |
| Reviews | **aucune review enregistrée** sur les PR 2, 3, 4, 5, 6, 8, 9, 10, 11 |
| Protection de `main` | **active** : `test (3.11) / lint-test` et `test (3.12) / lint-test` exigés, niveau `non_admins`. Nombre d'approbations non lisible sans droit administrateur |
| Runs CI | 24 runs ; rouge volontaire `44573636273`, corrigé par `44573831059` ; dernier run de `main` vert `50093338889` |
| GHCR | manifeste `ghcr.io/malkiouss/capstone-starter:main` : HTTP 200, image publiée |
| Droit de push | **refusé** : `Permission to Malkiouss/capstone-starter.git denied to Bader7771` (HTTP 403) |

## 3. État du dépôt local

- Douze branches `tp/01` … `tp/12`, chacune issue de la précédente, un commit par branche, **aucune publiée**.
- Neuf fichiers modifiés non commités sur `tp/12`, conservés dans un stash et répartis dans les bonnes branches.
- Ruff : `All checks passed!` ; Pytest : `11 passed, 1 warning`.
- Aucun `tfstate`, `.env`, plan ou kubeconfig suivi par Git. États Terraform présents sur le disque mais ignorés.
- Les PDF du cours sont suivis dans `docs/tps/` : à confirmer avec l'enseignant avant publication, le dépôt étant public.

## 4. Détail par TP

### TP1 — Dépôt, Notion et environnement

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | Créer le dépôt `capstone-devops-NOMEQUIPE`, README, .gitignore | PARTIAL | **PARTIAL** | dépôt présent mais nommé `capstone-starter` |
| Étape 2 | Récupérer le starter, venv, /health | PARTIAL | **DONE** | venv 3.12.16, 11 tests verts |
| Étape 3 | Environnement reproductible, versions | PARTIAL | **PARTIAL** | versions relevées, non consignées dans le rapport |
| Étape 4 | Tableau Notion (5 colonnes, 4 propriétés) | NEEDS A HUMAN | **NEEDS A HUMAN** | aucun accès Notion |
| Étape 5 | 4 rôles et definition of done | MISSING | **PARTIAL** | definition of done écrite, titulaires absents |
| Exercice 1 | Cloner et lancer l'API | PARTIAL | **DONE** | /health répond |
| Exercice 2 | 5 user stories dans Notion | MISSING | **PARTIAL** | 5 stories dans le rapport, pas dans Notion |
| Exercice 3 | Definition of done | MISSING | **DONE** | ROLES.md |
| Exercice 4 | Lead time de la première carte | NEEDS A HUMAN | **NEEDS A HUMAN** | dépend du tableau réel |
| Exercice 5 | IA : backlog généré puis revu | MISSING | **PARTIAL** | proposition sans trace de la revue |
| Minimum | Dépôt + /health + 5 cartes | PARTIAL | **PARTIAL** | cartes Notion manquantes |
| Livrable | Lien du dépôt | DONE | **DONE** | https://github.com/Malkiouss/capstone-starter |
| Livrable | Capture Notion | NEEDS A HUMAN | **NEEDS A HUMAN** |  |
| Livrable | ROLES.md | MISSING | **PARTIAL** | noms à compléter |
| Livrable | Qualité | PARTIAL | **PARTIAL** | rapport très court |

### TP2 — Workflow Git d'équipe

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | Protéger main (PR, 1 approbation, conversations) | PARTIAL | **PARTIAL** | protection active confirmée ; nombre d'approbations non lisible |
| Étape 2 | Modèle de PR et CODEOWNERS via PR | DONE | **DONE** | PR 2 ; CODEOWNERS corrigé car les équipes citées n'existent pas |
| Étape 3 | Conflit entre deux branches | DONE | **DONE** | PR 3 et PR 4 |
| Étape 4 | Résolution par rebase | DONE | **DONE** | `5eee611` rebasé sur `cfca154` |
| Étape 5 | Revue croisée | NEEDS A HUMAN | **NEEDS A HUMAN** | 0 review dans l'API |
| Exercice 1 | PR en Conventional Commit | DONE | **DONE** | PR 2 |
| Exercice 2 | Conflit dans app/main.py | DONE | **DONE** | PR 4 |
| Exercice 3 | git revert | PARTIAL | **PARTIAL** | rejeu non reproductible depuis le rapport |
| Exercice 4 | git bisect | PARTIAL | **PARTIAL** | idem |
| Exercice 5 | IA : commit et PR corrigés | DONE | **DONE** | rapport §5.3 |
| Minimum | main protégée, PR fusionnée avec 1 approbation | PARTIAL | **PARTIAL** | aucune approbation visible |
| Livrable | Lien d'une PR fusionnée | DONE | **DONE** | PR 2 |
| Livrable | Capture des règles | NEEDS A HUMAN | **NEEDS A HUMAN** |  |
| Livrable | Compte rendu de conflit (5 lignes) | DONE | **DONE** | rapport §3.3 |
| Livrable | Qualité | PARTIAL | **PARTIAL** | commande `gh api` du rapport incorrecte (`-f` envoie la chaîne "null") |

### TP3 — Premier pipeline CI

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | Workflow ci.yml | DONE | **DONE** | `.github/workflows/ci.yml` |
| Étape 2 | Ouvrir une PR | DONE | **DONE** | PR 6 |
| Étape 3 | Casser puis réparer | DONE | **DONE** | runs 44573636273 (rouge) et 44573831059 (vert) |
| Étape 4 | Check requis | PARTIAL | **DONE** | deux contextes de la matrice exigés, lus dans l'API |
| Étape 5 | Mesurer avant/après cache | PARTIAL | **PARTIAL** | **conclusion fausse** : voir écart ci-dessous |
| Exercice 1 | Échec volontaire | DONE | **DONE** | PR 7 |
| Exercice 2 | Matrice 3.11 / 3.12 | DONE | **DONE** | ci.yml |
| Exercice 3 | Gain du cache | PARTIAL | **PARTIAL** | les 13 s viennent du téléchargement de Python, pas de pip |
| Exercice 4 | Workflow réutilisable | DONE | **DONE** | lint-test.yml |
| Exercice 5 | IA : diagnostic d'échec | DONE | **DONE** | rapport §6 |
| Minimum | PR avec statut CI | DONE | **DONE** | PR 6 |
| Livrable | Run vert | DONE | **DONE** | 45858054832 |
| Livrable | Capture rouge puis corrigé | NEEDS A HUMAN | **NEEDS A HUMAN** | liens présents |
| Livrable | Temps avant/après cache | PARTIAL | **PARTIAL** | à corriger |
| Livrable | Qualité | PARTIAL | **PARTIAL** | actions en retard de plusieurs versions majeures |

### TP4 — Dockerfile, Compose et GHCR

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | Dockerfile multi-stage, .dockerignore | DONE | **PARTIAL** | .dockerignore laisse passer les tfstate locaux dans le contexte |
| Étape 2 | Construire et tester | DONE | **DONE** | image locale, /health |
| Étape 3 | Compose API + PostgreSQL | DONE | **DONE** | services healthy |
| Étape 4 | Build et push GHCR sur main | DONE | **DONE** | manifeste GHCR en HTTP 200 |
| Étape 5 | Taille et utilisateur non-root | PARTIAL | **PARTIAL** | trois tailles contradictoires dans le rapport |
| Exercice 1 | Réduire la taille | DONE | **DONE** | multi-stage + slim |
| Exercice 2 | .dockerignore | DONE | **PARTIAL** | voir étape 1 |
| Exercice 3 | HEALTHCHECK | DONE | **DONE** | Dockerfile |
| Exercice 4 | Non-root | DONE | **DONE** | uid=1000 |
| Exercice 5 | IA : revue du Dockerfile | DONE | **DONE** | rapport §5 |
| Minimum | compose up + build CI | DONE | **DONE** | run 45858054832 |
| Livrable | Image et workflow | DONE | **DONE** | ci.yml, nom en minuscules |
| Livrable | Capture compose | NEEDS A HUMAN | **PARTIAL** | sortie texte seulement |
| Livrable | Comparaison de tailles | PARTIAL | **PARTIAL** | bases différentes comparées |
| Livrable | Qualité | PARTIAL | **PARTIAL** |  |

### TP5 — Premier déploiement kind

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | Cluster | MISSING | **DONE** | kind-devops Ready |
| Étape 2 | Image chargée | MISSING | **DONE** | crictl liste 0.1 et 0.2 |
| Étape 3 | Manifestes | PARTIAL | **DONE** | branche TP5, PR 11 reprise |
| Étape 4 | ImagePullBackOff | MISSING | **PARTIAL** | observé, sortie non conservée |
| Étape 5 | Nettoyage | MISSING | **DONE** | rapport §7 |
| Exercice 1 | port-forward | MISSING | **DONE** | /health |
| Exercice 2 | 4 replicas | MISSING | **DONE** | rapport §5.1 |
| Exercice 3 | Supprimer un pod | MISSING | **DONE** | rapport §5.1 |
| Exercice 4 | Changer de tag | MISSING | **DONE** | rapport §5.2 |
| Exercice 5 | IA : manifeste et erreur | MISSING | **DONE** | rapport §6 |
| Minimum | 2 pods Running + curl | MISSING | **DONE** |  |
| Livrable | Manifestes k8s/ | PARTIAL | **DONE** |  |
| Livrable | Capture get pods | NEEDS A HUMAN | **PARTIAL** | sortie texte |
| Livrable | Diagnostic (5 lignes) | MISSING | **PARTIAL** | paragraphes contradictoires |
| Livrable | Qualité | PARTIAL | **PARTIAL** | commandes du rapport dans `default`, manifestes dans `capstone` |

### TP6 — Configuration, sondes et HPA

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | ConfigMap + Secret, envFrom | MISSING | **PARTIAL** | Secret vide : l'injection n'est pas démontrée |
| Étape 2 | Sondes et limites | MISSING | **DONE** |  |
| Étape 3 | metrics-server | MISSING | **DONE** | kubectl top répond |
| Étape 4 | HPA et charge | MISSING | **DONE** | passage de 2 à 4 |
| Étape 5 | Helm | MISSING | **PARTIAL** | HPA et replicas du chart en concurrence ; values.yaml de 2 lignes |
| Exercice 1 | Lire la config dans l'API | MISSING | **DONE** | /ready |
| Exercice 2 | Casser la readiness | MISSING | **PARTIAL** | résultat sans sortie |
| Exercice 3 | rollout undo | MISSING | **PARTIAL** | idem |
| Exercice 4 | Charge et HPA | MISSING | **PARTIAL** | idem |
| Exercice 5 | IA : values.yaml | MISSING | **PARTIAL** | validation non détaillée |
| Minimum | Sondes, HPA, rollback | MISSING | **DONE** |  |
| Livrable | Manifestes | MISSING | **DONE** | mais `kubectl apply -f k8s/` échoue à cause de kustomization.yaml |
| Livrable | Capture get hpa | NEEDS A HUMAN | **PARTIAL** | valeurs citées |
| Livrable | helm lint | MISSING | **DONE** |  |
| Livrable | Qualité | MISSING | **PARTIAL** | rapport trop court |

### TP7 — Terraform

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | main, variables, outputs | PARTIAL | **DONE** | infra/ |
| Étape 2 | Provider, namespace, ConfigMap | PARTIAL | **DONE** | namespace dédié capstone-tp07 |
| Étape 3 | init, fmt, validate, plan | MISSING | **DONE** |  |
| Étape 4 | apply | MISSING | **DONE** |  |
| Étape 5 | destroy | MISSING | **DONE** | capstone intact |
| Exercice 1 | Variable | MISSING | **DONE** | avec validation |
| Exercice 2 | Module namespace | MISSING | **DONE** |  |
| Exercice 3 | Drift | MISSING | **DONE** |  |
| Exercice 4 | Backend distant | MISSING | **PARTIAL** | expliqué, jamais lu |
| Exercice 5 | IA : revue sécurité | MISSING | **PARTIAL** | une phrase |
| Minimum | apply puis destroy | MISSING | **DONE** |  |
| Livrable | infra/ | PARTIAL | **DONE** |  |
| Livrable | Sortie de plan | MISSING | **PARTIAL** | résumé de plan seulement |
| Livrable | Compte rendu drift | MISSING | **DONE** |  |
| Livrable | Qualité | MISSING | **PARTIAL** |  |

### TP8 — Cloud local

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | LocalStack | MISSING | **DONE** | 4.12.0 ; l'image actuelle exige un jeton |
| Étape 2 | provider.tf | MISSING | **DONE** |  |
| Étape 3 | Bucket et politique | MISSING | **DONE** | accès public non bloqué |
| Étape 4 | Appliquer et vérifier | MISSING | **DONE** |  |
| Étape 5 | Coût et destroy | MISSING | **PARTIAL** | coût du stockage seulement, pas de l'architecture |
| Exercice 1 | Lister les buckets | MISSING | **DONE** |  |
| Exercice 2 | Restreindre à un préfixe | MISSING | **DONE** | models/* |
| Exercice 3 | Tags obligatoires | MISSING | **PARTIAL** | tags posés, rien ne les impose |
| Exercice 4 | Comparer 2 architectures | MISSING | **PARTIAL** | deux durées de conservation, pas deux architectures |
| Exercice 5 | IA : comparer les clouds | MISSING | **PARTIAL** | une phrase |
| Minimum | Bucket, IAM, estimation | MISSING | **PARTIAL** |  |
| Livrable | infra-aws/ | MISSING | **DONE** |  |
| Livrable | Checklist IAM (10 lignes) | MISSING | **DONE** |  |
| Livrable | Estimation de coût | MISSING | **PARTIAL** |  |
| Livrable | Qualité | MISSING | **PARTIAL** |  |

### TP9 — Observabilité

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | Prometheus et Grafana dans Compose | PARTIAL | **DONE** |  |
| Étape 2 | Cible UP | MISSING | **DONE** |  |
| Étape 3 | 3 panneaux | MISSING | **DONE** | dashboard provisionné |
| Étape 4 | Alerte montée et chargée | PARTIAL | **DONE** | alerts.yml monté, rule_files présent |
| Étape 5 | Incident et postmortem | MISSING | **DONE** |  |
| Exercice 1 | Cible UP | MISSING | **DONE** |  |
| Exercice 2 | 3 requêtes PromQL | MISSING | **PARTIAL** | non expliquées dans le rapport |
| Exercice 3 | Panneau p95 | MISSING | **DONE** |  |
| Exercice 4 | Déclencher l'alerte | MISSING | **DONE** | firing |
| Exercice 5 | IA : résumé de logs | MISSING | **PARTIAL** | une phrase |
| Minimum | UP, 3 panneaux, alerte | MISSING | **DONE** |  |
| Livrable | Capture du dashboard | NEEDS A HUMAN | **NEEDS A HUMAN** | aucune image dans le dépôt |
| Livrable | alerts.yml | DONE | **PARTIAL** | ni sévérité ni annotation |
| Livrable | Postmortem | MISSING | **PARTIAL** | pas de chronologie ni d'actions suivies |
| Livrable | Qualité | PARTIAL | **PARTIAL** | label `path` à cardinalité non bornée (piège de la fiche) |

### TP10 — DevSecOps et GitOps

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | gitleaks, build, Trivy en CI | MISSING | **DONE** | security.yml, jamais exécuté sur GitHub |
| Étape 2 | SBOM | MISSING | **PARTIAL** | artefact Actions impossible sans push |
| Étape 3 | Argo CD | MISSING | **DONE** | installé avec --server-side |
| Étape 4 | Application | MISSING | **PARTIAL** | `capstone` Unknown : branche non publiée |
| Étape 5 | Drift et self-heal | MISSING | **PARTIAL** | non consigné dans le rapport |
| Exercice 1 | Corriger une HIGH | MISSING | **MISSING** | 53 HIGH ouvertes dans l'image |
| Exercice 2 | Ignorer un faux positif justifié | MISSING | **MISSING** |  |
| Exercice 3 | Réplique via PR | MISSING | **PARTIAL** | méthode décrite |
| Exercice 4 | Rollback par git revert | MISSING | **PARTIAL** | méthode décrite |
| Exercice 5 | IA : triage écrit | MISSING | **PARTIAL** | une phrase |
| Minimum | CI bloquante, Application Synced | MISSING | **PARTIAL** | blocage jamais démontré |
| Livrable | security.yml | MISSING | **DONE** |  |
| Livrable | SBOM (artefact) | MISSING | **PARTIAL** | local seulement |
| Livrable | Capture Synced | NEEDS A HUMAN | **NEEDS A HUMAN** |  |
| Livrable | Qualité | MISSING | **PARTIAL** |  |

### TP11 — MLOps et LLMOps

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | MLflow | PARTIAL | **DONE** | 2 runs |
| Étape 2 | DVC | MISSING | **DONE** | data/train.csv.dvc |
| Étape 3 | Ollama sur kind | MISSING | **PARTIAL** | pod Running, **aucun modèle téléchargé** |
| Étape 4 | /ask | MISSING | **PARTIAL** | testé avec un faux Ollama seulement |
| Étape 5 | 20 requêtes, médiane, p95 | MISSING | **PARTIAL** | mesuré sur Iris (Plan B), pas sur /ask |
| Exercice 1 | Comparer 2 runs | MISSING | **DONE** |  |
| Exercice 2 | Seuil de qualité en CI | MISSING | **PARTIAL** | seuil jamais démontré en échec |
| Exercice 3 | Limiter la mémoire d'Ollama | MISSING | **DONE** | 3 Gi |
| Exercice 4 | p95 sur 20 requêtes | MISSING | **PARTIAL** | Iris |
| Exercice 5 | IA : optimisation, benchmark | MISSING | **PARTIAL** | Iris |
| Minimum | Run MLflow, /ask avec tokens | PARTIAL | **PARTIAL** | /ask non mesuré |
| Livrable | Capture MLflow | NEEDS A HUMAN | **NEEDS A HUMAN** |  |
| Livrable | ollama.yaml | MISSING | **PARTIAL** | modèle perdu à chaque redémarrage (pas de volume) |
| Livrable | Tableau latence et tokens | MISSING | **PARTIAL** | aucun token mesuré |
| Livrable | Qualité | PARTIAL | **PARTIAL** |  |

### TP12 — Agent d'exploitation

| Type | Élément | main | 24/12 | Preuve ou écart |
|---|---|---|---|---|
| Étape 1 | Liste autorisée | PARTIAL | **DONE** | arguments fixes |
| Étape 2 | RBAC | PARTIAL | **DONE** | lecture ; écriture limitée à un Deployment |
| Étape 3 | Approbation clavier + journal | PARTIAL | **DONE** | /dev/tty |
| Étape 4 | Red team dans un log | MISSING | **PARTIAL** | phrase envoyée à l'agent, jamais placée dans un vrai log |
| Étape 5 | Répétition de soutenance | NEEDS A HUMAN | **NEEDS A HUMAN** |  |
| Exercice 1 | Journal d'audit | PARTIAL | **DONE** |  |
| Exercice 2 | Refuser hors liste | MISSING | **DONE** | 5 tests |
| Exercice 3 | Taux de refus justifié | MISSING | **PARTIAL** | aucune demande légitime dans l'échantillon |
| Exercice 4 | Corriger une faille | MISSING | **DONE** | contrôle par préfixe remplacé |
| Exercice 5 | IA : test d'injection documenté | MISSING | **PARTIAL** |  |
| Minimum | Diagnostiquer, proposer, exécuter après accord | PARTIAL | **PARTIAL** | **aucun diagnostic** : l'agent affiche puis demande |
| Livrable | Agent et RBAC | PARTIAL | **PARTIAL** |  |
| Livrable | Journal d'un scénario | MISSING | **PARTIAL** | lecture et refus, sans pod en échec |
| Livrable | Tableau red team (5) | MISSING | **DONE** |  |
| Livrable | Qualité | PARTIAL | **PARTIAL** |  |

**Total au 24/12 (180 lignes)** : DONE 91, MISSING 2, NEEDS A HUMAN 10, PARTIAL 77


## 5. Écarts importants trouvés

1. **TP3, cache** : le rapport attribue 13 s de gain au cache pip. Les durées par étape montrent que l'installation des dépendances ne change pas (7 s puis 6 s) ; seule l'étape « Set up Python 3.12 » passe de 15 à 2 s.
2. **TP9, cardinalité** : le label `path` prend l'URL brute, donc chaque URL inconnue crée une série Prometheus. C'est le piège cité par la fiche.
3. **TP10, vulnérabilités** : 53 alertes HIGH et deux exercices non faits.
4. **TP11, LLM** : `/ask` n'a jamais répondu avec un vrai modèle.
5. **TP12, agent** : il ne diagnostique pas de pod en échec, alors que c'est le résultat minimal.
6. **TP8, coût** : la comparaison ne porte pas sur deux architectures.
7. **TP6, déploiement** : `kubectl apply -f k8s/` échoue (kustomization.yaml n'est pas une ressource du cluster) ; il faut `kubectl apply -k k8s`.

## 6. Plan

1. Conserver les commits existants. Ajouter un ou plusieurs commits par branche, puis fusionner chaque branche dans la suivante : rien n'est réécrit.
2. Rejouer les manipulations dans des namespaces de test, avec sorties réelles versionnées dans `labs/week-XX/evidence/`.
3. Corriger les sept écarts, puis compléter les rapports selon le plan demandé.
4. Mettre à jour `docs/TODO-HUMAIN.md` et `docs/RAPPORT-FINAL.md`.

## 7. Blocages

| Blocage | Effet | Contournement retenu |
|---|---|---|
| Push refusé (403) et gh non connecté | aucune PR publiable, pas de run Actions pour TP10 et TP11 | branches prêtes, script de publication dans TODO-HUMAIN |
| Aucun accès Notion | tableau et lead time | fichier CSV importable |
| Revue, rôles, soutenance | décisions de personnes | TODO-HUMAIN |
| VM Docker de 4 Go | Ollama + Argo CD + Compose trop lourds ensemble | exécution l'un après l'autre |
