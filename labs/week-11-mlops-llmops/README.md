# TP11 · Expériences et inférence locale

Le starter entraînait un modèle Iris avec un seul réglage. Le script compare deux valeurs de C sur la même partition stratifiée et impose une accuracy minimale de 0,90 pour le meilleur candidat. La CI reprend le test. Le jeu Iris provient de seaborn-data. Le déploiement Ollama a une limite mémoire de 3 Gi. Le nouvel endpoint renvoie les tokens générés comptés par Ollama et la durée de l’appel, mesurée par une horloge monotone.

```sh
MLFLOW_TRACKING_URI=sqlite:///tracking.db python ml/train.py
mlflow ui --backend-store-uri sqlite:///tracking.db --port 5000
kubectl --context kind-devops -n capstone exec deploy/ollama -- ollama pull llama3.2:1b
kubectl --context kind-devops -n capstone port-forward svc/capstone-api 8080:80
python ml/benchmark.py > mesures.csv
```

Pour le benchmark IA, borner la génération à 32 tokens est une hypothèse d’optimisation. Garder prompt, modèle, matériel et température constants, séparer l’échauffement, comparer deux séries de vingt et contrôler la qualité des réponses. p95 utilise ici le 19e temps trié.

## Livrables du barème sur 20

La fiche énumère quatre critères sans attribuer de points par critère. Les cases ouvertes indiquent la preuve restante.

- [ ] Capture MLflow. Joindre la capture des deux expériences.
- [x] Manifeste ollama.yaml. Manifestes de déploiement et Service.
- [x] Tableau de mesures (latence, tokens). Conserver les mesures réelles produites au benchmark.
- [ ] Qualite : etapes reproductibles (README), commits propres, aucun secret. Vérifier la CI après publication.

Les actions de l’équipe sont regroupées dans [TODO-HUMAIN](../../docs/TODO-HUMAIN.md).

## Données et résultats MLflow

Pour restaurer le petit échantillon depuis un clone propre : `cp data/iris-source.csv data/train.csv`, puis `dvc status`. Le pointeur DVC indique 3 857 octets et l’empreinte 8013bac35f120430e98ec3c6d20bf499. Le CSV source est conservé dans Git pour que la CI fonctionne aussi sans serveur de données.

| C | Accuracy sur le même échantillon |
|---:|---:|
| 0,1 | 0,9667 |
| 1,0 | 1,0000 |

Le meilleur score franchit le seuil 0,90. Un seul découpage Iris ne suffit pas à garantir la généralisation. L’instance de contrôle locale utilise SQLite dans /tmp/capstone-tracking-dec23.db et l’interface sur le port 5051.

## Plan B exécuté et benchmark IA

Dans kind, le téléchargement de l’image Ollama n’a pas terminé avant la progression maximale du Deployment. Le nœud annonçait 4 012 336 Ki de mémoire allouable. Après le test de remplacement, le Deployment Ollama a été ramené à zéro. Aucune latence LLM ni aucun nombre de tokens n’a été obtenu.

Le Plan B sert le meilleur classifieur scikit-learn par HTTP sur localhost. Proposition IA : charger le modèle en mémoire au démarrage plutôt que le relire sur disque à chaque requête. Même modèle, même entrée et une requête d’échauffement par configuration. Les vingt réponses de chaque série ont rendu setosa. Les fichiers iris-avant.csv et iris-apres.csv contiennent les mesures de bout en bout.

| Configuration | n | Médiane | p95 | Tokens |
|---|---:|---:|---:|---|
| Relecture du modèle à chaque requête | 20 | 1,6010 ms | 2,6430 ms | Sans objet |
| Modèle conservé en mémoire | 20 | 1,9258 ms | 2,4895 ms | Sans objet |

Le p95 diminue légèrement, mais la médiane augmente. Ces deux séries ne démontrent pas de gain global sur cette machine. Pour reproduire, utiliser Python 3.12 avec mlflow, scikit-learn, pandas, joblib, fastapi, requests et uvicorn. Restaurer le CSV, exporter IRIS_MODEL_PATH vers un fichier local temporaire, exécuter ml/train.py puis lancer `CACHE_MODEL=0 uvicorn ml.serve:app --port 18081`. Dans un deuxième terminal, exécuter `python ml/benchmark_iris.py 18081`. Répéter avec CACHE_MODEL=1 sur 18082. Charger uniquement le modèle construit localement.

Pour /ask, deux tests supplémentaires vérifient le rejet d’un prompt vide et la transmission du décompte renvoyé par un Ollama simulé. Ces tests vérifient le contrat HTTP. Les seuls temps d’inférence mesurés ici concernent Iris.
