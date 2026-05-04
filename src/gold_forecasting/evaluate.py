from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mape = np.mean(np.abs((y_true - y_pred) / np.clip(np.abs(y_true), 1e-8, None))) * 100
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "mape": float(mape),
        "r2": float(r2_score(y_true, y_pred)),
    }


def summarize_seed_metrics(rows: list[dict[str, object]], split: str, model: str) -> list[dict[str, object]]:
    frame = pd.DataFrame(rows)
    summary = []
    mean_row = {"split": split, "model": model, "seed": "mean"}
    std_row = {"split": split, "model": model, "seed": "std"}
    for col in ("mae", "rmse", "mape", "r2"):
        mean_row[col] = float(frame[col].mean())
        std_row[col] = float(frame[col].std(ddof=0))
    summary.extend([mean_row, std_row])
    return summary


def save_dataframe(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")


def _require_matplotlib():
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError("matplotlib is required for plot generation.") from exc
    return plt


def save_price_prediction_plot(df: pd.DataFrame, path: Path, title: str) -> None:
    plt = _require_matplotlib()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df["date"], df["close"], label="Actual Close", linewidth=1.2)
    for col, label in (
        ("naive_pred", "Naive"),
        ("prophet_pred", "Prophet"),
        ("lstm_pred", "LSTM"),
        ("hybrid_pred", "Prophet-LSTM"),
    ):
        if col in df:
            ax.plot(df["date"], df[col], label=label, linewidth=1.0)
    ax.set_title(title)
    ax.set_xlabel("Date")
    ax.set_ylabel("Price")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def save_residual_histogram(df: pd.DataFrame, path: Path) -> None:
    plt = _require_matplotlib()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(df["residual"].dropna(), bins=40, alpha=0.85, edgecolor="black")
    ax.set_title("Prophet Residual Distribution")
    ax.set_xlabel("Residual")
    ax.set_ylabel("Frequency")
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def save_metric_bar_plot(df: pd.DataFrame, path: Path, split: str) -> None:
    plt = _require_matplotlib()
    frame = df[(df["split"] == split) & (df["seed"] == "mean")].copy()
    if frame.empty:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    metrics = ["mae", "rmse", "mape", "r2"]
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    palette = ["#5B8FF9", "#61DDAA", "#65789B", "#F6BD16", "#7262FD"]
    for ax, metric in zip(axes.flat, metrics):
        ax.bar(frame["model"], frame[metric], color=palette[: len(frame)])
        ax.set_title(metric.upper())
        ax.tick_params(axis="x", rotation=20)
    fig.suptitle(f"Model Comparison on {split.title()} Split")
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def save_equity_curve_plot(curves: pd.DataFrame, path: Path) -> None:
    plt = _require_matplotlib()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 6))
    for col in curves.columns:
        if col != "date":
            ax.plot(curves["date"], curves[col], label=col)
    ax.set_title("Equity Curve Comparison")
    ax.set_xlabel("Date")
    ax.set_ylabel("Equity")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def save_drawdown_plot(curves: pd.DataFrame, path: Path) -> None:
    plt = _require_matplotlib()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 6))
    for col in curves.columns:
        if col == "date":
            continue
        equity = curves[col]
        drawdown = equity / equity.cummax() - 1
        ax.plot(curves["date"], drawdown, label=col)
    ax.set_title("Drawdown Curve Comparison")
    ax.set_xlabel("Date")
    ax.set_ylabel("Drawdown")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)
