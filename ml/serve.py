"""Plan B TP11 : servir le modèle Iris retenu après comparaison des runs."""
import os
from contextlib import asynccontextmanager
from time import perf_counter

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field


@asynccontextmanager
async def lifespan(app):
    app.state.path = os.environ["IRIS_MODEL_PATH"]
    app.state.cached = joblib.load(app.state.path) if os.getenv("CACHE_MODEL") == "1" else None
    yield


app = FastAPI(lifespan=lifespan)


class Iris(BaseModel):
    measurements: list[float] = Field(min_length=4, max_length=4)


@app.post("/classify")
def classify(iris: Iris):
    start = perf_counter()
    model = app.state.cached
    if model is None:
        model = joblib.load(app.state.path)
    frame = pd.DataFrame([iris.measurements], columns=model.feature_names_in_)
    return {"label": model.predict(frame)[0], "latency_s": perf_counter() - start, "tokens": None}
