from __future__ import annotations

from itertools import product

import numpy as np
import pandas as pd


def run_backtest(
    pred_df: pd.DataFrame,
    fee: float,
    slippage: float,
    threshold: float,
    initial_capital: float = 100_000.0,
    risk_free_rate: float = 0.03,
    entry_col: str = "open",
    direction: str = "long_short",
) -> tuple[pd.DataFrame, dict[str, float]]:
    frame = pred_df.dropna(subset=[entry_col, "close", "pred_close"]).copy()
    frame["entry_price"] = frame[entry_col]
    frame["expected_return"] = (frame["pred_close"] - frame["entry_price"]) / frame["entry_price"]
    if direction == "long_only":
        frame["signal"] = (frame["expected_return"] > threshold).astype(int)
    else:
        frame["signal"] = np.select(
            [frame["expected_return"] > threshold, frame["expected_return"] < -threshold],
            [1, -1],
            default=0,
        )
    round_trip_cost = 2 * (fee + slippage)
    frame["raw_return"] = (frame["close"] - frame["entry_price"]) / frame["entry_price"]
    frame["strategy_return"] = frame["signal"] * frame["raw_return"] - frame["signal"].abs() * round_trip_cost
    frame["equity"] = initial_capital * (1 + frame["strategy_return"]).cumprod()
    metrics = compute_backtest_metrics(frame, initial_capital, risk_free_rate)
    metrics["threshold"] = float(threshold)
    metrics["entry_col"] = entry_col
    metrics["direction"] = direction
    return frame, metrics


def compute_backtest_metrics(frame: pd.DataFrame, initial_capital: float, risk_free_rate: float) -> dict[str, float]:
    returns = frame["strategy_return"].fillna(0.0)
    equity = frame["equity"]
    total_return = equity.iloc[-1] / initial_capital - 1
    annualized_return = (1 + total_return) ** (252 / max(len(frame), 1)) - 1
    volatility = returns.std(ddof=0) * np.sqrt(252)
    sharpe = 0.0 if volatility == 0 else (annualized_return - risk_free_rate) / volatility
    drawdown = equity / equity.cummax() - 1
    max_drawdown = abs(drawdown.min())
    calmar = 0.0 if max_drawdown == 0 else annualized_return / max_drawdown
    trades = int((frame["signal"] != 0).sum())
    win_rate = 0.0 if trades == 0 else float((frame.loc[frame["signal"] != 0, "strategy_return"] > 0).mean())
    return {
        "total_return": float(total_return),
        "annualized_return": float(annualized_return),
        "max_drawdown": float(max_drawdown),
        "sharpe": float(sharpe),
        "calmar": float(calmar),
        "win_rate": win_rate,
        "trades": float(trades),
    }


def buy_and_hold_equity(frame: pd.DataFrame, initial_capital: float = 100_000.0, entry_col: str = "open") -> pd.Series:
    returns = (frame["close"] - frame[entry_col]) / frame[entry_col]
    return initial_capital * (1 + returns).cumprod()


def flat_equity(frame: pd.DataFrame, initial_capital: float = 100_000.0) -> pd.Series:
    return pd.Series(initial_capital, index=frame.index, dtype=float)


def random_signal_equity(frame: pd.DataFrame, seed: int = 7, initial_capital: float = 100_000.0, entry_col: str = "open") -> pd.Series:
    rng = np.random.default_rng(seed)
    random_signal = rng.choice([-1, 0, 1], size=len(frame))
    returns = random_signal * ((frame["close"] - frame[entry_col]) / frame[entry_col])
    returns = returns - (np.abs(random_signal) * 0.0014)
    return initial_capital * (1 + returns).cumprod()


def select_best_threshold(
    pred_df: pd.DataFrame,
    thresholds: tuple[float, ...],
    fee: float,
    slippage: float,
    initial_capital: float,
    risk_free_rate: float,
    entry_col: str = "open",
    direction: str = "long_short",
    min_trades: int = 1,
) -> tuple[float, pd.DataFrame]:
    rows: list[dict[str, float]] = []
    best_threshold = thresholds[0]
    best_sharpe = -float("inf")
    for threshold in thresholds:
        _, metrics = run_backtest(
            pred_df,
            fee=fee,
            slippage=slippage,
            threshold=threshold,
            initial_capital=initial_capital,
            risk_free_rate=risk_free_rate,
            entry_col=entry_col,
            direction=direction,
        )
        rows.append(metrics)
        if metrics["trades"] >= min_trades and metrics["sharpe"] > best_sharpe:
            best_sharpe = metrics["sharpe"]
            best_threshold = threshold
    return best_threshold, pd.DataFrame(rows)


def sensitivity_analysis(
    pred_df: pd.DataFrame,
    thresholds: tuple[float, ...],
    fees: tuple[float, ...],
    slippages: tuple[float, ...],
    initial_capital: float,
    risk_free_rate: float,
    entry_col: str = "open",
    direction: str = "long_short",
) -> pd.DataFrame:
    rows: list[dict[str, float]] = []
    for threshold, fee, slippage in product(thresholds, fees, slippages):
        _, metrics = run_backtest(
            pred_df,
            fee=fee,
            slippage=slippage,
            threshold=threshold,
            initial_capital=initial_capital,
            risk_free_rate=risk_free_rate,
            entry_col=entry_col,
            direction=direction,
        )
        metrics["fee"] = fee
        metrics["slippage"] = slippage
        rows.append(metrics)
    return pd.DataFrame(rows)
