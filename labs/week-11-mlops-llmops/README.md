# TP11 — Suivi MLflow et API LLM sur Kubernetes

## 1. Objectif

Garder une trace de chaque entraînement, versionner les données, puis servir un petit LLM local et mesurer sa vitesse.

## 2. Ce qui existait déjà

- Sur `main` : `ml/train.py` du starter, un seul réglage. Pas de `k8s/ollama.yaml`, de DVC ni de route `/ask`.
- Sur la branche `tp/11` : deux runs MLflow, DVC, `/ask`, et le **Plan B** Iris, car le téléchargement d'Ollama avait échoué le 23 décembre.

## 3. Ce qui a été fait

**La voie principale fonctionne maintenant : Ollama tourne dans kind et `/ask` répond.** Les mesures Iris du Plan B sont conservées (`iris-avant.csv`, `iris-apres.csv`).

| Changement | Raison |
|---|---|
| Modèle stocké sur un volume (PVC) | un redémarrage ne retélécharge pas 1,3 Go |
| Ollama limité à 2 CPU et 3 Gi | il ne peut pas bloquer le cluster |
| `OLLAMA_NUM_THREAD=2` dans la ConfigMap | réponses environ 8 fois plus rapides (exercice 5) |
| Seuil réglable `MIN_ACCURACY` (0,90 par défaut) | permet de démontrer le refus d'un modèle |
| Image `capstone-api:0.4` | la fiche dit 0.2, déjà utilisée ; un tag ne doit pas changer de contenu |

**Choix à savoir défendre : un modèle local.** Aucune donnée ne part chez un tiers et aucun appel n'est facturé. En échange, il est lent et peu fiable (voir le TP9).

## 4. Commandes pour reproduire

```sh
# MLflow et DVC, dans un environnement Python 3.12
pip install mlflow scikit-learn pandas joblib requests dvc
cp data/iris-source.csv data/train.csv && dvc status
export MLFLOW_TRACKING_URI=sqlite:///tracking.db
python ml/train.py
mlflow server --backend-store-uri sqlite:///tracking.db --host 127.0.0.1 --port 5051
MIN_ACCURACY=1.01 python ml/train.py      # doit échouer

# API et modèle dans kind
docker build -t capstone-api:0.4 .
kind load docker-image capstone-api:0.4 --name devops
kubectl apply -k k8s && kubectl apply -f k8s/ollama.yaml
kubectl -n capstone exec deploy/ollama -- ollama pull llama3.2:1b

# Mesure
kubectl -n capstone port-forward svc/capstone-api 8080:80 &
python ml/benchmark.py http://localhost:8080 20 > mesures.csv
```

## 5. Sorties réelles (24 décembre 2026)

```json
{"answer":"Bonjour ! Comment puis-je vous aider aujourd'hui ?","tokens":12,"latency_s":4.33771829300008}
```

![Comparaison des deux runs dans MLflow](evidence/mlflow-comparaison.png)

Les captures viennent du vrai serveur MLflow local ([liste des runs](evidence/mlflow-runs.png)). Texte : [mlflow-dvc-seuil.txt](evidence/mlflow-dvc-seuil.txt).

## 6. Problèmes et solutions

| Problème | Solution |
|---|---|
| Téléchargement d'Ollama trop long le 23 décembre | refait le 24, modèle conservé sur le volume |
| Réponses en 18 secondes | nombre de threads aligné sur la limite CPU |
| Mesure coupée : `Connection refused` | le port-forward visait un pod en cours d'arrêt. Série relancée en entier une fois le déploiement stable |
| `docker build` ne crée pas de nouveau déploiement si le tag ne change pas | un tag par version |

## 7. Réponses aux exercices

**1. Comparer 2 runs.**

| Run | C | Accuracy |
|---|---:|---:|
| `likeable-tern-672` | 0,1 | 0,9667 |
| `illustrious-crab-325` | 1,0 | 1,0000 |

`C` règle la liberté du modèle : plus il est grand, plus le modèle colle aux données. **100 % ne prouve pas un modèle parfait** : le test ne contient que 30 fleurs, et l'écart entre les deux runs correspond à une seule.

**2. Seuil de qualité en CI.** `model.yml` lance `ml/train.py`, qui échoue sous 0,90. Le refus est vérifié en local avec un seuil impossible : `Seuil accuracy 1.01 non atteint : modèle refusé`, code de sortie 1. Le workflow n'a pas encore tourné sur GitHub.

**3. Limiter la mémoire d'Ollama.** `limits.memory: 3Gi`. Consommation relevée après la mesure : 1 645 Mi. Au-delà de la limite, Kubernetes tue le conteneur.

**4. p95 sur 20 requêtes** : **4,35 s** avec la configuration livrée (médiane 2,32 s). Le p95 est la 19e valeur sur 20 une fois triées.

**5. Exercice IA : optimisation puis benchmark.** Proposition de l'IA : Ollama choisit seul son nombre de threads, sans doute d'après les cœurs du nœud et non d'après la limite de 2 CPU du pod. Les threads en trop se gênent. Il faut donc imposer 2 threads.

| Série de 20 requêtes | Médiane | p95 | Tokens | Débit |
|---|---:|---:|---:|---:|
| Avant, choix automatique | 18,26 s | 22,42 s | 241 | 0,72 tok/s |
| Après, 2 threads | 2,32 s | 4,35 s | 244 | 4,55 tok/s |
| Après, 2e série | 1,93 s | 4,11 s | 242 | 4,88 tok/s |

**Vérification.** Même question, même modèle, même image, un appel d'échauffement exclu, seul le nombre de threads change. La seconde série « après », lancée après la série « avant », montre que le gain ne vient pas d'un simple échauffement. **Proposition acceptée.** Limites : une seule machine, une question courte, et la pile du TP9 tournait en même temps.

**DevOps et MLOps.** En DevOps, on versionne le code. En MLOps, on versionne aussi les données et le modèle, et on surveille la qualité des réponses, pas seulement les pannes.

## 8. Livrables et barème (/20)

La fiche ne donne pas de points par critère ; aucune note n'est estimée.

- [x] Capture MLflow
- [x] Manifeste `k8s/ollama.yaml`
- [x] Tableau de mesures (latence, tokens)
- [x] Qualité : étapes reproductibles, aucun secret

## 9. Ce qu'il te reste à faire

1. Après publication, vérifier que le workflow `Model quality` est vert.
2. Savoir expliquer la médiane, le p95 et le piège du score de 100 %.
3. Demander la relecture de la PR.
