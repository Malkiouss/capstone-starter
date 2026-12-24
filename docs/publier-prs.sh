#!/usr/bin/env bash
# Publie les 12 branches et ouvre une PR par TP, chacune basée sur la précédente.
# À lancer par une personne ayant le droit d'écriture, après `gh auth login`.
# Sans danger si on le relance : une PR déjà ouverte est ignorée. Ne fusionne rien, ne force rien.
set -euo pipefail

REPO=Malkiouss/capstone-starter
TITRES=(
  "docs(tp01): backlog, roles and environment"
  "docs(tp02): git workflow and branch protection"
  "ci(tp03): matrix pipeline and cache analysis"
  "build(tp04): container image and compose"
  "feat(tp05): first kind deployment"
  "feat(tp06): configuration, probes, HPA and Helm"
  "feat(tp07): terraform namespace, drift and remote state"
  "feat(tp08): local S3 and IAM with cost estimate"
  "feat(tp09): prometheus, grafana and incident"
  "ci(tp10): security gates and argo cd"
  "feat(tp11): mlflow, dvc and local LLM endpoint"
  "feat(tp12): guarded operations agent"
)

base=main
i=0
for branche in $(git for-each-ref --format='%(refname:short)' 'refs/heads/tp/*' | sort); do
  numero=$(printf '%02d' $((i + 1)))
  git push -u origin "$branche"
  if [ "$(gh pr list --repo "$REPO" --head "$branche" --state open --json number --jq length)" = 0 ]; then
    rapport=$(git ls-tree -d --name-only "$branche" labs/ | grep "week-$numero")
    gh pr create --repo "$REPO" --head "$branche" --base "$base" --title "${TITRES[$i]}" \
      --body "Rapport : \`$rapport/README.md\` (objectif, commandes, sorties réelles, exercices, reste à faire).

Travail préparé avec l'aide de Claude Code. Relecture par un membre de l'équipe demandée avant fusion.

🤖 Generated with [Claude Code](https://claude.com/claude-code)"
  fi
  base=$branche
  i=$((i + 1))
done
