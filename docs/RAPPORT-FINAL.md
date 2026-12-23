# Fil rouge DevOps et IA · Master IS2IA, ESISA

Le starter existait sur main au commit 95a8658. Les travaux historiques des TP02 à TP04 et la branche distante du TP05 ont été conservés. Le dossier infra-aws, le chart, les workflows sécurité et qualité du modèle, le dashboard et les manifestes GitOps manquaient. Ils sont maintenant dans le projet. Les douze branches locales partent chacune de la précédente. Le test de publication a reçu HTTP 403 ; aucune des douze nouvelles PR n’est ouverte.

## Résultats par semaine

| TP et compte rendu | Résultat vérifié | Reste pour le rendu |
|---|---|---|
| [01 · Culture DevOps](../labs/week-01-culture-devops/README.md) | Starter FastAPI fonctionnel, backlog de cinq stories, critères de fin et rôles définis. | Titulaires, cartes, lead time réel et capture Notion. |
| [02 · Git et GitHub](../labs/week-02-git-github/README.md) | PR historiques retrouvées, CODEOWNERS corrigé, régression identifiée par bisect puis annulée par revert. | Protection effective et revue par un équipier. La PR 4 n’a aucune review dans l’API publique. |
| [03 · CI](../labs/week-03-ci-github-actions/README.md) | Matrice 3.11/3.12, noms des deux checks confirmés, run rouge historique vérifié. | Captures et sélection des deux checks dans les paramètres. |
| [04 · Docker](../labs/week-04-docker/README.md) | Build local, UID 1000, API et base healthy, mesure comparative sur même base. | Capture Compose et vérification du paquet à remettre. |
| [05 · Kubernetes](../labs/week-05-kubernetes-1/README.md) | Deux pods Ready, /health via Service, remplacement de pod et retour à une révision saine. | Capture des pods et conserver la distinction entre observation historique et essai actuel. |
| [06 · HPA et Helm](../labs/week-06-kubernetes-2/README.md) | Installation Helm, sonde 404 puis rollback, passage de deux à quatre réplicas sous charge. | Capture du HPA. |
| [07 · Terraform](../labs/week-07-terraform/README.md) | OpenTofu crée deux ressources, identifie une dérive puis détruit les deux dans capstone-tp07. | Expliquer la limite de propriété du namespace à l’oral. |
| [08 · Cloud local](../labs/week-08-cloud-iam-finops/README.md) | Ancienne image Community LocalStack 4.12.0, bucket et politique appliqués puis détruits ; coût chiffré depuis le catalogue AWS. | Export du calculateur officiel. |
| [09 · Observabilité](../labs/week-09-observability/README.md) | Cible up, trois panneaux, HighErrorRate firing à environ 49,46 % de 5xx, postmortem. | Capture du dashboard sur la période de l’incident. |
| [10 · DevSecOps et GitOps](../labs/week-10-devsecops-gitops/README.md) | Gitleaks, SBOM local, 53 occurrences HIGH et zéro CRITICAL ; contrôleur et Application installés sur kind. | Branche distante, preuve Synced, essai self-heal, PR/revert et artefact Actions. Aucun faux positif justifié ni correctif paquet disponible dans le scan. |
| [11 · MLOps et LLMOps](../labs/week-11-mlops-llmops/README.md) | DVC, deux réglages tracés dans MLflow ; Plan B Iris servi et mesuré sur deux séries de vingt réponses. | Capture MLflow. Le téléchargement Ollama a dépassé le délai de progression ; les tokens LLM restent sans mesure. |
| [12 · Agent](../labs/week-12-agentic-devops/README.md) | Lecture réelle sous identité limitée, cinq refus sur cinq et journal avant action. | Décision clavier réelle si souhaitée, revue et soutenance. |

## Vérifications transversales

Python 3.12.16. Ruff : All checks passed! Pytest : 11 passed, 1 warning. L’avertissement concerne le client de test FastAPI/Starlette. Le test du chemin d’approbation utilise des mocks ; aucun redémarrage réel n’a été approuvé par l’agent pendant le TP. Les déploiements et rollbacks des autres TP ont été exécutés comme opérations de laboratoire distinctes.

Les états initiaux et le plan figurent dans [AUDIT](AUDIT.md). Les tâches d’équipe, la procédure de publication, les captures et les contrôles distants sont dans [TODO-HUMAIN](TODO-HUMAIN.md). Aucune note sur 20 n’est attribuée : les fiches listent les livrables et la correction revient à l’enseignant.

## Ressources locales pour la démonstration

Le cluster kind-devops, la release capstone-helm-demo et la pile Compose capstone-labs-dec23 ont été créés pour ces essais. Ils restent disponibles pour les captures. Le Deployment Ollama a été réduit à zéro après son délai de progression. Le conteneur LocalStack du TP08 a été arrêté et retiré après destroy. Les kubeconfigs temporaires de l’agent se trouvent hors dépôt dans ~/.kube et leurs jetons expirent après une heure. Les bases de suivi et états locaux ne sont pas versionnés.
