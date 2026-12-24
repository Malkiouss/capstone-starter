# TP2 — Workflow Git d'équipe

## 1. Objectif

Faire passer toute modification par une pull request : `main` protégée, conflit résolu proprement, relecture par une autre personne.

## 2. Ce qui existait déjà

Travail de novembre, conservé dans [rapport-initial.md](rapport-initial.md) : modèle de PR, CODEOWNERS, deux branches en conflit, exercices revert et bisect.

| PR | Contenu | État |
|---|---|---|
| [#2](https://github.com/Malkiouss/capstone-starter/pull/2) | modèle de PR et CODEOWNERS | fusionnée |
| [#3](https://github.com/Malkiouss/capstone-starter/pull/3) | `feat/a`, champ `service` | fusionnée |
| [#4](https://github.com/Malkiouss/capstone-starter/pull/4) | `feat/b`, champ `version`, en conflit avec #3 | fusionnée après rebase |

## 3. Ce qui a été fait

- **Protection vérifiée** par l'API publique : `main` est protégée et exige les deux checks de la matrice ([preuve](evidence/protection-main.json)).
- **CODEOWNERS corrigé** : il citait `@Malkiouss/dev-lead` et `@Malkiouss/ops-lead`. Ces équipes ne peuvent pas exister, car `Malkiouss` est un compte personnel et non une organisation. GitHub ignore alors la règle. Le propriétaire du dépôt est cité en attendant les vrais comptes.
- **Conflit, bisect et revert rejoués** dans un clone jetable ([sortie complète](evidence/rejeu-git.txt)).
- **Une commande du rapport initial corrigée**, voir §6.

**Choix à savoir défendre.** On pratique le *trunk-based development* : des branches courtes, fusionnées vite dans `main`. GitFlow ajoute des branches longues (`develop`, `release`), utiles si l'on maintient plusieurs versions en même temps, ce qui n'est pas notre cas.

## 4. Commandes pour reproduire

```sh
# État de la protection, sans compte
curl -s https://api.github.com/repos/Malkiouss/capstone-starter/branches/main

# Conflit
git fetch origin && git rebase origin/main
# corriger app/main.py entre <<<<<<< et >>>>>>>
git add app/main.py && git rebase --continue
git push --force-with-lease

# Trouver puis annuler le commit fautif
export PYTHONDONTWRITEBYTECODE=1
git bisect start HEAD <commit-sain>
git bisect run pytest -q
git bisect reset
git revert --no-edit <commit-fautif>
```

## 5. Sorties réelles (24 décembre 2026)

Conflit :

```text
$ git rebase conflit-a
CONFLICT (content): Merge conflict in app/main.py
error: could not apply a992021... fix(api): bump version to 1.0.1
$ git rebase --continue
Successfully rebased and updated refs/heads/conflit-b.
2 passed, 1 warning in 0.23s
```

Bisect et revert :

```text
90aca6468f793840703d29ace9c8595a624152da is the first bad commit
    feat(api): change health payload
$ git revert --no-edit 90aca64
[recherche b535742] Revert "feat(api): change health payload"
$ pytest -q
2 passed, 1 warning in 0.15s
```

Ces identifiants appartiennent au clone jetable, pas au dépôt.

## 6. Problèmes et solutions

| Problème | Cause | Solution |
|---|---|---|
| **Bisect a d'abord accusé un commit innocent** (`chore: note 1`) | `ok` et `ko` ont la même longueur et les fichiers ont été écrits dans la même seconde : Python a réutilisé un ancien `.pyc` | `export PYTHONDONTWRITEBYTECODE=1` et suppression des `__pycache__` avant le bisect |
| La commande `gh api … -f "required_status_checks=null"` du rapport initial est incorrecte | `-f` envoie toujours une chaîne : l'API reçoit le texte `"null"` | envoyer un corps JSON avec `--input -`, comme dans le rapport du TP3 |
| Aucune review visible sur les PR 2 à 10 alors qu'une approbation est annoncée comme obligatoire | la protection a le niveau `non_admins` : le propriétaire peut fusionner sans approbation | cocher « Do not allow bypassing the above settings » |

## 7. Réponses aux exercices

**1. PR avec Conventional Commit.** PR 2 : `chore(github): add PR template and CODEOWNERS`. Format : `type(périmètre): action`.

**2. Résoudre un conflit (compte rendu en 5 lignes).**
1. `feat/a` et `feat/b` modifient la même ligne de `/health` dans `app/main.py`.
2. La PR 3 est fusionnée en premier ; la PR 4 passe en `CONFLICTING`.
3. `git rebase origin/main` s'arrête et place les marqueurs dans le fichier.
4. Les deux champs sont gardés (`service` et `version`), puis tests et lint sont relancés.
5. `git push --force-with-lease` met la branche à jour ; il refuse si quelqu'un d'autre a poussé entre-temps.

**3. `git revert`.** Il crée un nouveau commit qui annule l'ancien, sans toucher à l'historique partagé. `git reset` réécrirait l'historique : interdit sur `main`.

**4. `git bisect`.** Recherche par dichotomie : 6 commits examinés en 2 étapes environ. Il faut un test fiable, sinon le résultat est faux, comme on l'a vu ci-dessus.

**5. Exercice IA.** Brouillon proposé : « update code ». Version corrigée : `feat(api): include version and service metadata in health check response`, avec une section « Comment tester ». Contrôle : le message a été comparé au diff réel, et les tests ont été lancés.

## 8. Livrables et barème (/20)

- [x] Lien d'une PR fusionnée : [#2](https://github.com/Malkiouss/capstone-starter/pull/2)
- [ ] Capture des règles de protection — **humain** (preuve JSON jointe, mais elle ne montre pas le nombre d'approbations)
- [x] Compte rendu de conflit en 5 lignes
- [ ] Qualité — revue croisée **à obtenir** : l'API ne montre aucune review

## 9. Ce qu'il te reste à faire

1. Capturer Settings → Branches et vérifier : PR obligatoire, 1 approbation, conversations résolues.
2. Faire relire une PR par une autre équipe avec la checklist du modèle de PR.
3. Remplacer `@Malkiouss` dans CODEOWNERS par les comptes des responsables, une fois invités sur le dépôt.
