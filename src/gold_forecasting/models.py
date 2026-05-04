from __future__ import annotations

import copy
import random
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from .config import PipelineConfig


def _require_prophet():
    try:
        from prophet import Prophet
    except ImportError as exc:
        raise ImportError("prophet is required. Install dependencies before running the pipeline.") from exc
    return Prophet


def _require_torch():
    try:
        import torch
        from torch import nn
        from torch.utils.data import DataLoader, TensorDataset
    except ImportError as exc:
        raise ImportError("torch is required. Install dependencies before running the pipeline.") from exc
    return torch, nn, DataLoader, TensorDataset


@dataclass(slots=True)
class WindowedData:
    X: np.ndarray
    y: np.ndarray
    dates: pd.Series
    indices: np.ndarray


@dataclass(slots=True)
class TrainedLSTM:
    model: object
    x_scaler: StandardScaler
    y_scaler: StandardScaler
    feature_cols: list[str]
    target_col: str
    window_size: int
    device: str
    best_val_loss: float


class SequenceRegressor:
    def __init__(self, input_size: int, hidden_sizes: tuple[int, int], dropout: float):
        _, nn, _, _ = _require_torch()
        self.net1 = nn.LSTM(input_size=input_size, hidden_size=hidden_sizes[0], batch_first=True)
        self.drop1 = nn.Dropout(dropout)
        self.net2 = nn.LSTM(input_size=hidden_sizes[0], hidden_size=hidden_sizes[1], batch_first=True)
        self.drop2 = nn.Dropout(dropout)
        self.head = nn.Linear(hidden_sizes[1], 1)

    def to(self, device: str):
        self.net1 = self.net1.to(device)
        self.drop1 = self.drop1.to(device)
        self.net2 = self.net2.to(device)
        self.drop2 = self.drop2.to(device)
        self.head = self.head.to(device)
        return self

    def parameters(self):
        return list(self.net1.parameters()) + list(self.net2.parameters()) + list(self.head.parameters())

    def state_dict(self):
        return {
            "net1": self.net1.state_dict(),
            "net2": self.net2.state_dict(),
            "head": self.head.state_dict(),
        }

    def load_state_dict(self, state: dict[str, dict[str, object]]):
        self.net1.load_state_dict(state["net1"])
        self.net2.load_state_dict(state["net2"])
        self.head.load_state_dict(state["head"])

    def train(self):
        self.net1.train()
        self.drop1.train()
        self.net2.train()
        self.drop2.train()
        self.head.train()

    def eval(self):
        self.net1.eval()
        self.drop1.eval()
        self.net2.eval()
        self.drop2.eval()
        self.head.eval()

    def __call__(self, x):
        out, _ = self.net1(x)
        out = self.drop1(out)
        out, _ = self.net2(out)
        out = self.drop2(out[:, -1, :])
        return self.head(out)


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    try:
        torch, _, _, _ = _require_torch()
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def fit_prophet(train_df: pd.DataFrame, target_col: str = "close") -> tuple[object, pd.DataFrame]:
    Prophet = _require_prophet()
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        changepoint_prior_scale=0.05,
        seasonality_prior_scale=10.0,
        holidays_prior_scale=10.0,
    )
    prophet_train = train_df[["date", target_col]].rename(columns={"date": "ds", target_col: "y"}).copy()
    model.fit(prophet_train)
    fitted = model.predict(prophet_train[["ds"]])
    return model, fitted


def predict_prophet(model: object, dates: pd.Series) -> pd.DataFrame:
    future = pd.DataFrame({"ds": pd.to_datetime(dates)})
    return model.predict(future)


def build_sequence_dataset(
    df: pd.DataFrame,
    feature_cols: list[str],
    target_col: str,
    window_size: int,
) -> WindowedData:
    frame = df.reset_index(drop=True).copy()
    values = frame[feature_cols + [target_col]].to_numpy(dtype=float)
    xs: list[np.ndarray] = []
    ys: list[float] = []
    dates: list[pd.Timestamp] = []
    indices: list[int] = []

    for idx in range(window_size, len(frame)):
        window = values[idx - window_size : idx, : len(feature_cols)]
        target = values[idx, len(feature_cols)]
        if np.isnan(window).any() or np.isnan(target):
            continue
        xs.append(window)
        ys.append(target)
        dates.append(pd.Timestamp(frame.loc[idx, "date"]))
        indices.append(idx)

    return WindowedData(
        X=np.asarray(xs, dtype=np.float32),
        y=np.asarray(ys, dtype=np.float32).reshape(-1, 1),
        dates=pd.Series(dates, name="date"),
        indices=np.asarray(indices, dtype=int),
    )


def build_residual_windows(df: pd.DataFrame, window_size: int = 60) -> tuple[np.ndarray, np.ndarray]:
    data = build_sequence_dataset(df, feature_cols=["residual"], target_col="residual", window_size=window_size)
    return data.X, data.y


def _fit_scalers(X_train: np.ndarray, y_train: np.ndarray) -> tuple[StandardScaler, StandardScaler]:
    x_scaler = StandardScaler()
    y_scaler = StandardScaler()
    x_scaler.fit(X_train.reshape(-1, X_train.shape[-1]))
    y_scaler.fit(y_train)
    return x_scaler, y_scaler


def _transform_features(X: np.ndarray, scaler: StandardScaler) -> np.ndarray:
    shape = X.shape
    transformed = scaler.transform(X.reshape(-1, shape[-1])).reshape(shape)
    return transformed.astype(np.float32)


def _transform_targets(y: np.ndarray, scaler: StandardScaler) -> np.ndarray:
    return scaler.transform(y).astype(np.float32)


def fit_lstm(X_train: np.ndarray, y_train: np.ndarray, X_val: np.ndarray, y_val: np.ndarray, config: PipelineConfig) -> TrainedLSTM:
    return train_sequence_model(X_train, y_train, X_val, y_val, [], "", config, seed=config.seeds[0])


def train_sequence_model(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    feature_cols: list[str],
    target_col: str,
    config: PipelineConfig,
    seed: int,
) -> TrainedLSTM:
    torch, nn, DataLoader, TensorDataset = _require_torch()
    set_seed(seed)
    x_scaler, y_scaler = _fit_scalers(X_train, y_train)
    X_train_scaled = _transform_features(X_train, x_scaler)
    X_val_scaled = _transform_features(X_val, x_scaler)
    y_train_scaled = _transform_targets(y_train, y_scaler)
    y_val_scaled = _transform_targets(y_val, y_scaler)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = SequenceRegressor(input_size=X_train.shape[-1], hidden_sizes=config.hidden_sizes, dropout=config.dropout).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=config.learning_rate)
    criterion = nn.MSELoss()

    train_loader = DataLoader(
        TensorDataset(torch.from_numpy(X_train_scaled), torch.from_numpy(y_train_scaled)),
        batch_size=config.batch_size,
        shuffle=True,
    )
    val_x = torch.from_numpy(X_val_scaled).to(device)
    val_y = torch.from_numpy(y_val_scaled).to(device)

    best_state = copy.deepcopy(model.state_dict())
    best_loss = float("inf")
    stale_epochs = 0

    for _ in range(config.epochs):
        model.train()
        for batch_x, batch_y in train_loader:
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)
            optimizer.zero_grad()
            preds = model(batch_x)
            loss = criterion(preds, batch_y)
            loss.backward()
            optimizer.step()

        model.eval()
        with torch.no_grad():
            val_preds = model(val_x)
            val_loss = criterion(val_preds, val_y).item()

        if val_loss < best_loss:
            best_loss = val_loss
            best_state = copy.deepcopy(model.state_dict())
            stale_epochs = 0
        else:
            stale_epochs += 1
            if stale_epochs >= config.patience:
                break

    model.load_state_dict(best_state)
    return TrainedLSTM(
        model=model,
        x_scaler=x_scaler,
        y_scaler=y_scaler,
        feature_cols=feature_cols,
        target_col=target_col,
        window_size=config.window_size,
        device=device,
        best_val_loss=best_loss,
    )


def predict_sequence_model(bundle: TrainedLSTM, X: np.ndarray) -> np.ndarray:
    torch, _, _, _ = _require_torch()
    bundle.model.eval()
    X_scaled = _transform_features(X, bundle.x_scaler)
    with torch.no_grad():
        preds_scaled = bundle.model(torch.from_numpy(X_scaled).to(bundle.device)).cpu().numpy()
    return bundle.y_scaler.inverse_transform(preds_scaled).reshape(-1)


def predict_next_close(history_df: pd.DataFrame, prophet_model: object, lstm_model: TrainedLSTM) -> tuple[float, float, float]:
    next_date = pd.bdate_range(history_df["date"].iloc[-1], periods=2)[-1]
    prophet_log_pred = float(predict_prophet(prophet_model, pd.Series([next_date]))["yhat"].iloc[0])
    prophet_pred = float(np.exp(prophet_log_pred))

    feature_frame = history_df[lstm_model.feature_cols].tail(lstm_model.window_size)
    if len(feature_frame) < lstm_model.window_size:
        raise ValueError("Not enough history to produce the next-step prediction.")
    X = feature_frame.to_numpy(dtype=np.float32).reshape(1, lstm_model.window_size, -1)
    residual_pred = float(predict_sequence_model(lstm_model, X)[0])
    final_pred = float(np.exp(prophet_log_pred + residual_pred))
    return prophet_pred, residual_pred, final_pred
