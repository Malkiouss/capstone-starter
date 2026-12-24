"""Deux expériences sur une partition fixe du jeu de données versionné."""
import os
from pathlib import Path

import joblib
import mlflow
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

data = pd.read_csv(Path(__file__).resolve().parents[1] / "data/train.csv")
train, test = train_test_split(data, test_size=0.2, random_state=0, stratify=data.target)
mlflow.set_experiment("capstone")
scores = []
best_model = None
for regularization in (0.1, 1.0):
    with mlflow.start_run():
        clf = LogisticRegression(max_iter=200, C=regularization)
        clf.fit(train.drop(columns="target"), train.target)
        score = clf.score(test.drop(columns="target"), test.target)
        mlflow.log_params({"C": regularization, "split_seed": 0})
        mlflow.log_metric("accuracy", score)
        if not scores or score > max(scores):
            best_model = clf
        scores.append(score)
        print(f"C={regularization} accuracy={score:.4f}")
threshold = float(os.getenv("MIN_ACCURACY", "0.90"))
if max(scores) < threshold:
    raise SystemExit(f"Seuil accuracy {threshold} non atteint : modèle refusé")

if path := os.getenv("IRIS_MODEL_PATH"):
    joblib.dump(best_model, path)
