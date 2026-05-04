from __future__ import annotations

import pickle
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .config import PipelineConfig
from .data import feature_columns, prepare_dataset
from .models import SequenceRegressor, TrainedLSTM, build_sequence_dataset, fit_prophet, predict_prophet, predict_sequence_model, train_sequence_model
from .pipeline import _fit_prophet_stage, _temporal_holdout


def _require_torch():
    try:
        import torch
    except ImportError as exc:
        raise ImportError("torch is required for model export and inference.") from exc
    return torch


def export_inference_model(
    config: PipelineConfig,
    model_dir: Path,
    dataset_csv: Path | None = None,
    seed: int | None = None,
) -> Path:
    model_dir.mkdir(parents=True, exist_ok=True)
    plots_dir = config.output_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    if dataset_csv is not None:
        dataset = pd.read_csv(dataset_csv, parse_dates=["date"])
    else:
        dataset = prepare_dataset(config.start_date, config.end_date)

    prophet_model, _ = fit_prophet(dataset, target_col="log_close")
    stage_df = _fit_prophet_stage(dataset, dataset, plots_dir, make_component_plot=False)
    residual_windowed = build_sequence_dataset(
        stage_df,
        feature_cols=feature_columns(include_exogenous=True),
        target_col="residual_return",
        window_size=config.window_size,
    )
    train_data, val_data = _temporal_holdout(residual_windowed)
    selected_seed = seed if seed is not None else config.seeds[0]
    lstm_bundle = train_sequence_model(
        train_data.X,
        train_data.y,
        val_data.X,
        val_data.y,
        feature_cols=feature_columns(include_exogenous=True),
        target_col="residual_return",
        config=config,
        seed=selected_seed,
    )

    torch = _require_torch()
    torch.save(
        {
            "state_dict": lstm_bundle.model.state_dict(),
            "input_size": len(lstm_bundle.feature_cols),
            "hidden_sizes": config.hidden_sizes,
            "dropout": config.dropout,
        },
        model_dir / "lstm_residual_return.pt",
    )

    with (model_dir / "prophet_model.pkl").open("wb") as file:
        pickle.dump(prophet_model, file)

    with (model_dir / "scalers.pkl").open("wb") as file:
        pickle.dump(
            {
                "x_scaler": lstm_bundle.x_scaler,
                "y_scaler": lstm_bundle.y_scaler,
            },
            file,
        )

    feature_history = stage_df[["date", "close", "log_close", "prophet_log_yhat", "prophet_log_return"] + lstm_bundle.feature_cols].tail(
        config.window_size
    )
    feature_history.to_csv(model_dir / "feature_history.csv", index=False)

    metadata = {
        "config": {
            **asdict(config),
            "output_dir": str(config.output_dir),
            "threshold_grid": list(config.threshold_grid),
            "fee_grid": list(config.fee_grid),
            "slippage_grid": list(config.slippage_grid),
            "hidden_sizes": list(config.hidden_sizes),
        },
        "feature_cols": lstm_bundle.feature_cols,
        "target_col": lstm_bundle.target_col,
        "window_size": config.window_size,
        "seed": selected_seed,
        "last_date": str(pd.Timestamp(stage_df["date"].iloc[-1]).date()),
        "last_close": float(stage_df["close"].iloc[-1]),
        "best_val_loss": float(lstm_bundle.best_val_loss),
    }
    with (model_dir / "metadata.pkl").open("wb") as file:
        pickle.dump(metadata, file)

    return model_dir


class GoldForecastPredictor:
    def __init__(self, model_dir: Path):
        self.model_dir = model_dir
        self.torch = _require_torch()

        with (model_dir / "prophet_model.pkl").open("rb") as file:
            self.prophet_model = pickle.load(file)
        with (model_dir / "scalers.pkl").open("rb") as file:
            scalers = pickle.load(file)
        with (model_dir / "metadata.pkl").open("rb") as file:
            self.metadata: dict[str, Any] = pickle.load(file)

        checkpoint = self.torch.load(model_dir / "lstm_residual_return.pt", map_location="cpu", weights_only=False)
        self.device = "cuda" if self.torch.cuda.is_available() else "cpu"
        model = SequenceRegressor(
            input_size=int(checkpoint["input_size"]),
            hidden_sizes=tuple(checkpoint["hidden_sizes"]),
            dropout=float(checkpoint["dropout"]),
        ).to(self.device)
        model.load_state_dict(checkpoint["state_dict"])
        self.bundle = TrainedLSTM(
            model=model,
            x_scaler=scalers["x_scaler"],
            y_scaler=scalers["y_scaler"],
            feature_cols=list(self.metadata["feature_cols"]),
            target_col=str(self.metadata["target_col"]),
            window_size=int(self.metadata["window_size"]),
            device=self.device,
            best_val_loss=float(self.metadata["best_val_loss"]),
        )
        self.feature_history = pd.read_csv(model_dir / "feature_history.csv", parse_dates=["date"])

    def predict_latest(self) -> dict[str, Any]:
        last_date = pd.Timestamp(self.metadata["last_date"])
        next_date = pd.bdate_range(last_date, periods=2)[-1]
        forecast_dates = pd.Series([last_date, next_date])
        forecast = predict_prophet(self.prophet_model, forecast_dates)
        last_prophet_log = float(forecast["yhat"].iloc[0])
        next_prophet_log = float(forecast["yhat"].iloc[1])
        prophet_log_return = next_prophet_log - last_prophet_log

        feature_frame = self.feature_history[self.bundle.feature_cols].tail(self.bundle.window_size)
        X = feature_frame.to_numpy(dtype=np.float32).reshape(1, self.bundle.window_size, -1)
        residual_return_pred = float(predict_sequence_model(self.bundle, X)[0])
        final_log_return = prophet_log_return + residual_return_pred
        last_close = float(self.metadata["last_close"])
        predicted_close = float(last_close * np.exp(final_log_return))
        predicted_return = float(predicted_close / last_close - 1)

        threshold = 0.003
        signal = "long" if predicted_return > threshold else "short" if predicted_return < -threshold else "flat"
        return {
            "source": "live-python-model",
            "last_date": str(last_date.date()),
            "next_date": str(pd.Timestamp(next_date).date()),
            "last_close": last_close,
            "prophet_log_return_pred": float(prophet_log_return),
            "residual_return_pred": residual_return_pred,
            "predicted_log_return": float(final_log_return),
            "predicted_return": predicted_return,
            "predicted_close": predicted_close,
            "signal": signal,
            "threshold": threshold,
            "device": self.device,
            "model_dir": str(self.model_dir),
        }
