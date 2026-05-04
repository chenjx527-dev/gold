from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .inference import GoldForecastPredictor


app = FastAPI(title="Gold Forecasting Model API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def get_predictor() -> GoldForecastPredictor:
    model_dir = Path(os.getenv("GOLD_MODEL_DIR", "artifacts_model"))
    return GoldForecastPredictor(model_dir)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/predict/latest")
def predict_latest() -> dict[str, object]:
    return get_predictor().predict_latest()
