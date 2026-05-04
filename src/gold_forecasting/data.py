from __future__ import annotations

from dataclasses import dataclass
import time

import numpy as np
import pandas as pd


TICKERS = {
    "gold": ["GC=F"],
    "dxy": ["DX-Y.NYB", "DX=F"],
    "vix": ["^VIX"],
    "silver": ["SI=F"],
    "oil": ["CL=F"],
}


@dataclass(slots=True)
class SplitData:
    train: pd.DataFrame
    val: pd.DataFrame
    test: pd.DataFrame
    train_end: int
    val_end: int


def _require_yfinance():
    try:
        import yfinance as yf
    except ImportError as exc:
        raise ImportError(
            "yfinance is required to download market data. Install requirements.txt first."
        ) from exc
    return yf


def _normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    frame.columns = [str(col).lower().replace(" ", "_") for col in frame.columns]
    frame.index = pd.to_datetime(frame.index).tz_localize(None)
    return frame


def download_symbol(symbol: str, start_date: str, end_date: str | None = None) -> pd.DataFrame:
    yf = _require_yfinance()
    last_error: Exception | None = None
    for _ in range(3):
        try:
            frame = yf.download(symbol, start=start_date, end=end_date, auto_adjust=False, progress=False)
            if not frame.empty:
                return _normalize_columns(frame)
            last_error = ValueError(f"No data returned for symbol {symbol}.")
        except Exception as exc:
            last_error = exc
        time.sleep(2)
    raise ValueError(f"Failed to download symbol {symbol}: {last_error}")


def download_market_data(start_date: str, end_date: str | None = None) -> dict[str, pd.DataFrame]:
    result: dict[str, pd.DataFrame] = {}
    for name, symbols in TICKERS.items():
        last_error: Exception | None = None
        for symbol in symbols:
            try:
                result[name] = download_symbol(symbol, start_date, end_date)
                last_error = None
                break
            except Exception as exc:
                last_error = exc
        if last_error is not None:
            raise last_error
    return result


def align_factor_series(gold_dates: pd.Series, factor_frame: pd.DataFrame, value_col: str = "close") -> pd.Series:
    idx = pd.DatetimeIndex(gold_dates)
    aligned = factor_frame.reindex(idx)[value_col].ffill()
    return aligned.reset_index(drop=True)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.copy()
    frame["log_close"] = np.log(frame["close"])
    frame["log_return"] = frame["log_close"].diff()
    frame["gold_return"] = frame["close"].pct_change()
    for factor_name in ("dxy", "vix", "silver", "oil"):
        frame[f"{factor_name}_return"] = frame[factor_name].pct_change()
    for lag in range(1, 6):
        frame[f"lag_{lag}"] = frame["close"].shift(lag)
    for window in (7, 14, 30):
        frame[f"roll_mean_{window}"] = frame["close"].rolling(window).mean()
        frame[f"roll_vol_{window}"] = frame["gold_return"].rolling(window).std()
        frame[f"roll_return_mean_{window}"] = frame["gold_return"].rolling(window).mean()
    return frame.dropna().reset_index(drop=True)


def prepare_dataset(start_date: str, end_date: str | None = None) -> pd.DataFrame:
    raw = download_market_data(start_date, end_date)
    gold = raw["gold"].rename_axis("date").reset_index()
    gold.columns = [str(col).lower() for col in gold.columns]
    dataset = gold[["date", "open", "high", "low", "close", "volume"]].copy()

    for factor_name in ("dxy", "vix", "silver", "oil"):
        dataset[factor_name] = align_factor_series(dataset["date"], raw[factor_name])

    dataset = dataset.sort_values("date").reset_index(drop=True)
    dataset = add_features(dataset)
    return dataset


def split_dataset(df: pd.DataFrame, train_ratio: float = 0.70, val_ratio: float = 0.15) -> SplitData:
    n = len(df)
    if n < 200:
        raise ValueError("Dataset is too small after cleaning. Increase history length.")
    train_end = int(n * train_ratio)
    val_end = int(n * (train_ratio + val_ratio))
    return SplitData(
        train=df.iloc[:train_end].copy(),
        val=df.iloc[train_end:val_end].copy(),
        test=df.iloc[val_end:].copy(),
        train_end=train_end,
        val_end=val_end,
    )


def feature_columns(include_exogenous: bool = True) -> list[str]:
    cols = ["residual_return", "gold_return"]
    if include_exogenous:
        cols.extend(["dxy_return", "vix_return", "silver_return", "oil_return"])
    return cols


def direct_lstm_feature_columns() -> list[str]:
    return [
        "gold_return",
        "log_return",
        "dxy_return",
        "vix_return",
        "silver_return",
        "oil_return",
        "roll_return_mean_7",
        "roll_vol_7",
    ]
