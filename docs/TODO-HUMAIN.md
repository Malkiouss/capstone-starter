# Actions de l’équipe

## Publier les branches et demander les revues

Le test de push a reçu HTTP 403 pour Bader7771 sur Malkiouss/capstone-starter. gh auth status indique qu’aucune session GitHub CLI n’est connectée. Un propriétaire doit donner accès en écriture au compte de l’équipe ou publier depuis un compte déjà habilité. Se connecter avec gh auth login dans son propre terminal.

Depuis la racine, vérifier git remote -v puis publier les douze branches et ouvrir les PR en chaîne. Chaque PR doit montrer uniquement le TP correspondant. La PR historique 11 reste indépendante. Exécuter dans bash. Si la boucle est interrompue, reprendre à la première branche sans PR en donnant comme base sa devancière.

```bash
set -e
base=main
for head in $(git for-each-ref --format='%(refname:short)' 'refs/heads/tp/*' | sort); do
  git push -u origin "$head"
  gh pr create --repo Malkiouss/capstone-starter --head "$head" --base "$base" \
    --title "$(git log -1 --format=%s "$head")" \
    --body "Voir le rapport dans labs/ pour les changements, vérifications et preuves du TP. Revue par un équipier demandée."
  base=$head
done
```

Demander ensuite à un équipier de lire le diff et les résultats des contrôles, de poser ses questions sur la PR et de rendre un avis sous sa propre identité. Aucune fusion demandée.

## Preuves à joindre

| TP | Action et preuve |
|---|---|
| 01 | Dans Notion créer une base Kanban avec Backlog, Prêt, En cours, En revue et Terminé. Ajouter Semaine, Assigné, Priorité et Lien PR. Relire les cinq stories proposées, affecter les quatre responsabilités dans ROLES.md, dater la première carte et calculer son délai jusqu’à Terminé. Capturer le tableau sans données privées. |
| 02 | Dans Settings → Rules ou Branches, exiger PR, une approbation et résolution des conversations. Vérifier que les personnes de CODEOWNERS ont accès en écriture. Capturer les règles effectives et ajouter le lien de la revue croisée. |
| 03 | Après exécution CI, sélectionner les deux contextes exacts test (3.11) / lint-test et test (3.12) / lint-test. Capturer le run rouge 44573636273 et le vert 44573831059. Comparer les étapes de cache sous les mêmes conditions ; conserver durée et indication hit/miss. |
| 04 | Depuis la racine, capturer docker compose -p capstone-labs-dec23 ps avec api et db healthy. Ouvrir le paquet GHCR du dépôt et vérifier le tag main. |
| 05 | Exécuter kubectl --context kind-devops -n capstone get pods -o wide. Capturer les pods capstone-api Ready en affichant le contexte et le namespace. |
| 06 | Pendant une charge locale bornée, capturer kubectl --context kind-devops -n capstone get hpa montrant CPU et réplicas. |
| 07 | Expliquer oralement le diff debug → info et la séparation capstone-tp07/capstone. Les preuves textuelles sont déjà dans le rapport. |
| 08 | Dans AWS Pricing Calculator comparer 10 et 20 Go S3 Standard en us-east-1 avec 10 000 GET, sans transfert. Joindre l’export avec région, hypothèses et date. Ce calcul ne nécessite aucun déploiement. |
| 09 | Ouvrir Grafana sur localhost:3000, tableau API capstone, sélectionner la fenêtre de l’incident (20:03–20:10 UTC le 23 décembre) et capturer les trois panneaux. |
| 10 | Après publication de tp/10-devsecops-gitops, vérifier le statut Synced dans Argo CD ; tester une dérive de api-settings, vérifier sa restauration, puis capturer la révision. Télécharger le SBOM depuis Actions. Ne classer une alerte comme faux positif qu’après vérification documentée. |
| 11 | Ouvrir MLflow sur localhost:5051, expérience capstone, sélectionner les deux runs et capturer C et accuracy. |
| 12 | Pour une démonstration de redémarrage, renouveler les deux kubeconfigs de laboratoire si expirés, lancer python agent/agent.py, lire la proposition puis saisir personnellement le mot de confirmation seulement si l’action est voulue. Vérifier audit.log et le rollout. Répartir 10 minutes entre pipeline, déploiement, incident et garde-fou, puis réserver 5 minutes de questions à l’équipe évaluatrice. |

Les fiches demandent un chronométrage. Les durées antérieures non enregistrées sont inconnues. Mesurer les étapes pendant une répétition réelle si cette preuve est exigée.

Pour compléter la voie Ollama du TP11 après le Plan B, utiliser un nœud local disposant de suffisamment d’espace pour l’image, ses couches décompressées et le modèle. Réappliquer k8s/ollama.yaml, vérifier le rollout, télécharger le modèle puis exécuter ml/benchmark.py via le port-forward de l’API. Les mesures Iris remises concernent exclusivement le classifieur.

TP05 : pour une capture fraîche d’ImagePullBackOff, attendre que les téléchargements du nœud soient terminés, répéter sur la release isolée capstone-helm-demo et consigner get pods, describe et les événements avant rollout undo. TP10 : attendre les pods Argo CD Ready et vérifier que repo-server répond avant de diagnostiquer la révision Git. Le contrôle automatique a refusé la création d’un miroir Git sans authentification dans le cluster, qui aurait exposé le dépôt et les PDF aux autres pods. La validation distante utilise la branche publiée par un compte autorisé.
