from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .backtest import (
    buy_and_hold_equity,
    flat_equity,
    random_signal_equity,
    run_backtest,
    select_best_threshold,
    sensitivity_analysis,
)
from .config import PipelineConfig
from .data import direct_lstm_feature_columns, feature_columns, prepare_dataset, split_dataset
from .evaluate import (
    compute_metrics,
    save_dataframe,
    save_drawdown_plot,
    save_equity_curve_plot,
    save_metric_bar_plot,
    save_price_prediction_plot,
    save_residual_histogram,
    summarize_seed_metrics,
)
from .models import WindowedData, build_sequence_dataset, fit_prophet, predict_prophet, predict_sequence_model, set_seed, train_sequence_model


def _make_dirs(output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    plots_dir = output_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)
    return output_dir, plots_dir


def _split_windowed(windowed: WindowedData, split_df: pd.DataFrame) -> WindowedData:
    mask = windowed.dates.isin(pd.to_datetime(split_df["date"]))
    mask_np = mask.to_numpy()
    return WindowedData(
        X=windowed.X[mask_np],
        y=windowed.y[mask_np],
        dates=windowed.dates[mask].reset_index(drop=True),
        indices=windowed.indices[mask_np],
    )


def _temporal_holdout(windowed: WindowedData, holdout_ratio: float = 0.10) -> tuple[WindowedData, WindowedData]:
    holdout_size = max(1, int(len(windowed.X) * holdout_ratio))
    split_at = max(1, len(windowed.X) - holdout_size)
    train = WindowedData(
        X=windowed.X[:split_at],
        y=windowed.y[:split_at],
        dates=windowed.dates.iloc[:split_at].reset_index(drop=True),
        indices=windowed.indices[:split_at],
    )
    holdout = WindowedData(
        X=windowed.X[split_at:],
        y=windowed.y[split_at:],
        dates=windowed.dates.iloc[split_at:].reset_index(drop=True),
        indices=windowed.indices[split_at:],
    )
    return train, holdout


def _average_seed_predictions(predictions: list[np.ndarray]) -> np.ndarray:
    return np.vstack(predictions).mean(axis=0)


def _collect_seed_metrics(
    y_true: np.ndarray,
    seed_predictions: list[np.ndarray],
    split: str,
    model: str,
    seeds: list[int],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for seed, preds in zip(seeds, seed_predictions):
        row = {"split": split, "model": model, "seed": seed}
        row.update(compute_metrics(y_true, preds))
        rows.append(row)
    rows.extend(summarize_seed_metrics(rows, split=split, model=model))
    return rows


def _train_seed_predictions(
    train_data: WindowedData,
    val_data: WindowedData,
    predict_data: WindowedData,
    feature_cols: list[str],
    target_col: str,
    config: PipelineConfig,
) -> list[np.ndarray]:
    outputs: list[np.ndarray] = []
    for seed in config.seeds:
        set_seed(seed)
        bundle = train_sequence_model(
            train_data.X,
            train_data.y,
            val_data.X,
            val_data.y,
            feature_cols=feature_cols,
            target_col=target_col,
            config=config,
            seed=seed,
        )
        outputs.append(predict_sequence_model(bundle, predict_data.X))
    return outputs


def _fit_prophet_stage(
    base_df: pd.DataFrame,
    fit_df: pd.DataFrame,
    plots_dir: Path,
    make_component_plot: bool = False,
) -> pd.DataFrame:
    prophet_model, _ = fit_prophet(fit_df, target_col="log_close")
    forecast = predict_prophet(prophet_model, base_df["date"])
    stage_df = base_df.copy()
    stage_df["prophet_log_yhat"] = forecast["yhat"].to_numpy()
    stage_df["prophet_pred"] = np.exp(stage_df["prophet_log_yhat"])
    stage_df["prophet_log_return"] = stage_df["prophet_log_yhat"].diff()
    stage_df["residual"] = stage_df["log_close"] - stage_df["prophet_log_yhat"]
    stage_df["residual_return"] = stage_df["log_return"] - stage_df["prophet_log_return"]

    if make_component_plot:
        try:
            fig = prophet_model.plot_components(forecast)
            fig.savefig(plots_dir / "prophet_components.png", dpi=180)
            fig.clf()
        except Exception:
            pass

    return stage_df


def _returns_to_prices(previous_close: np.ndarray, predicted_log_returns: np.ndarray) -> np.ndarray:
    return previous_close * np.exp(predicted_log_returns)


def _baseline_metric_rows(predictions: pd.DataFrame, split_name: str, pred_col: str, model_name: str) -> list[dict[str, object]]:
    frame = predictions.dropna(subset=["close", pred_col]).copy()
    row = {"split": split_name, "model": model_name, "seed": "single"}
    row.update(compute_metrics(frame["close"].to_numpy(), frame[pred_col].to_numpy()))
    return [row]


def _benchmark_rows(mode: str, curves: pd.DataFrame, initial_capital: float, risk_free_rate: float, threshold: float) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for strategy in [col for col in curves.columns if col != "date"]:
        returns = curves[strategy].pct_change().fillna(0.0)
        total_return = float(curves[strategy].iloc[-1] / initial_capital - 1)
        annualized_return = float((1 + total_return) ** (252 / max(len(curves), 1)) - 1)
        max_drawdown = float(abs((curves[strategy] / curves[strategy].cummax() - 1).min()))
        volatility = float(returns.std(ddof=0) * np.sqrt(252))
        sharpe = 0.0 if volatility == 0 else (annualized_return - risk_free_rate) / volatility
        calmar = 0.0 if max_drawdown == 0 else annualized_return / max_drawdown
        rows.append(
            {
                "mode": mode,
                "strategy": strategy,
                "total_return": total_return,
                "annualized_return": annualized_return,
                "max_drawdown": max_drawdown,
                "sharpe": float(sharpe),
                "calmar": float(calmar),
                "win_rate": float((returns > 0).mean()),
                "trades": float((strategy != "flat") * len(returns)),
                "threshold": float(threshold),
            }
        )
    return rows


def run_pipeline(config: PipelineConfig) -> None:
    output_dir, plots_dir = _make_dirs(config.output_dir)

    base_dataset = prepare_dataset(config.start_date, config.end_date)
    splits = split_dataset(base_dataset, train_ratio=config.train_ratio, val_ratio=config.val_ratio)
    train_val_df = pd.concat([splits.train, splits.val], ignore_index=True)

    val_stage_df = _fit_prophet_stage(base_dataset, splits.train, plots_dir, make_component_plot=False)
    test_stage_df = _fit_prophet_stage(base_dataset, train_val_df, plots_dir, make_component_plot=config.make_plots)
    save_dataframe(test_stage_df, output_dir / "clean_dataset.csv")

    predictions = base_dataset[["date", "open", "close"]].copy()
    predictions["prev_close"] = base_dataset["close"].shift(1)
    predictions["naive_pred"] = predictions["prev_close"]
    predictions["prophet_pred"] = np.nan
    predictions["lstm_pred"] = np.nan
    predictions["hybrid_pred"] = np.nan
    predictions["hybrid_no_exog_pred"] = np.nan
    predictions["prophet_log_return_pred"] = np.nan
    predictions["lstm_log_return_pred"] = np.nan
    predictions["hybrid_log_return_pred"] = np.nan
    predictions["hybrid_no_exog_log_return_pred"] = np.nan
    predictions["residual"] = test_stage_df["residual"]
    predictions["residual_return"] = test_stage_df["residual_return"]
    prev_close_lookup = predictions.set_index("date")["prev_close"]

    val_mask = predictions["date"].isin(splits.val["date"])
    test_mask = predictions["date"].isin(splits.test["date"])
    predictions.loc[val_mask, "prophet_pred"] = val_stage_df.loc[val_mask, "prophet_pred"].to_numpy()
    predictions.loc[test_mask, "prophet_pred"] = test_stage_df.loc[test_mask, "prophet_pred"].to_numpy()
    predictions.loc[val_mask, "prophet_log_return_pred"] = val_stage_df.loc[val_mask, "prophet_log_return"].to_numpy()
    predictions.loc[test_mask, "prophet_log_return_pred"] = test_stage_df.loc[test_mask, "prophet_log_return"].to_numpy()

    direct_windowed = build_sequence_dataset(
        base_dataset,
        feature_cols=direct_lstm_feature_columns(),
        target_col="log_return",
        window_size=config.window_size,
    )
    train_direct = _split_windowed(direct_windowed, splits.train)
    val_direct = _split_windowed(direct_windowed, splits.val)
    train_val_direct = _split_windowed(direct_windowed, train_val_df)
    test_direct = _split_windowed(direct_windowed, splits.test)
    trainval_direct_train, trainval_direct_holdout = _temporal_holdout(train_val_direct)

    direct_val_return_preds = _train_seed_predictions(
        train_direct,
        val_direct,
        val_direct,
        feature_cols=direct_lstm_feature_columns(),
        target_col="log_return",
        config=config,
    )
    direct_test_return_preds = _train_seed_predictions(
        trainval_direct_train,
        trainval_direct_holdout,
        test_direct,
        feature_cols=direct_lstm_feature_columns(),
        target_col="log_return",
        config=config,
    )

    val_prev_close = prev_close_lookup.loc[pd.to_datetime(val_direct.dates)].to_numpy()
    test_prev_close = prev_close_lookup.loc[pd.to_datetime(test_direct.dates)].to_numpy()
    direct_val_price_preds = [_returns_to_prices(val_prev_close, preds) for preds in direct_val_return_preds]
    direct_test_price_preds = [_returns_to_prices(test_prev_close, preds) for preds in direct_test_return_preds]

    val_residual_windowed = build_sequence_dataset(
        val_stage_df,
        feature_cols=feature_columns(include_exogenous=True),
        target_col="residual_return",
        window_size=config.window_size,
    )
    val_residual_no_exog_windowed = build_sequence_dataset(
        val_stage_df,
        feature_cols=feature_columns(include_exogenous=False),
        target_col="residual_return",
        window_size=config.window_size,
    )
    test_residual_windowed = build_sequence_dataset(
        test_stage_df,
        feature_cols=feature_columns(include_exogenous=True),
        target_col="residual_return",
        window_size=config.window_size,
    )
    test_residual_no_exog_windowed = build_sequence_dataset(
        test_stage_df,
        feature_cols=feature_columns(include_exogenous=False),
        target_col="residual_return",
        window_size=config.window_size,
    )

    train_residual = _split_windowed(val_residual_windowed, splits.train)
    val_residual = _split_windowed(val_residual_windowed, splits.val)
    train_residual_no_exog = _split_windowed(val_residual_no_exog_windowed, splits.train)
    val_residual_no_exog = _split_windowed(val_residual_no_exog_windowed, splits.val)
    train_val_residual = _split_windowed(test_residual_windowed, train_val_df)
    test_residual = _split_windowed(test_residual_windowed, splits.test)
    train_val_residual_no_exog = _split_windowed(test_residual_no_exog_windowed, train_val_df)
    test_residual_no_exog = _split_windowed(test_residual_no_exog_windowed, splits.test)

    trainval_residual_train, trainval_residual_holdout = _temporal_holdout(train_val_residual)
    trainval_residual_no_exog_train, trainval_residual_no_exog_holdout = _temporal_holdout(train_val_residual_no_exog)

    hybrid_val_residual_return_preds = _train_seed_predictions(
        train_residual,
        val_residual,
        val_residual,
        feature_cols=feature_columns(include_exogenous=True),
        target_col="residual_return",
        config=config,
    )
    hybrid_test_residual_return_preds = _train_seed_predictions(
        trainval_residual_train,
        trainval_residual_holdout,
        test_residual,
        feature_cols=feature_columns(include_exogenous=True),
        target_col="residual_return",
        config=config,
    )
    no_exog_val_residual_return_preds = _train_seed_predictions(
        train_residual_no_exog,
        val_residual_no_exog,
        val_residual_no_exog,
        feature_cols=feature_columns(include_exogenous=False),
        target_col="residual_return",
        config=config,
    )
    no_exog_test_residual_return_preds = _train_seed_predictions(
        trainval_residual_no_exog_train,
        trainval_residual_no_exog_holdout,
        test_residual_no_exog,
        feature_cols=feature_columns(include_exogenous=False),
        target_col="residual_return",
        config=config,
    )

    predictions.loc[predictions["date"].isin(val_direct.dates), "lstm_log_return_pred"] = _average_seed_predictions(direct_val_return_preds)
    predictions.loc[predictions["date"].isin(test_direct.dates), "lstm_log_return_pred"] = _average_seed_predictions(direct_test_return_preds)
    predictions.loc[predictions["date"].isin(val_direct.dates), "lstm_pred"] = _average_seed_predictions(direct_val_price_preds)
    predictions.loc[predictions["date"].isin(test_direct.dates), "lstm_pred"] = _average_seed_predictions(direct_test_price_preds)

    val_prophet_log_returns = val_stage_df.loc[val_stage_df["date"].isin(val_residual.dates), "prophet_log_return"].to_numpy()
    test_prophet_log_returns = test_stage_df.loc[test_stage_df["date"].isin(test_residual.dates), "prophet_log_return"].to_numpy()
    val_prophet_log_returns_no_exog = val_stage_df.loc[val_stage_df["date"].isin(val_residual_no_exog.dates), "prophet_log_return"].to_numpy()
    test_prophet_log_returns_no_exog = test_stage_df.loc[test_stage_df["date"].isin(test_residual_no_exog.dates), "prophet_log_return"].to_numpy()

    val_prev_close_hybrid = prev_close_lookup.loc[pd.to_datetime(val_residual.dates)].to_numpy()
    test_prev_close_hybrid = prev_close_lookup.loc[pd.to_datetime(test_residual.dates)].to_numpy()
    val_prev_close_hybrid_no_exog = prev_close_lookup.loc[pd.to_datetime(val_residual_no_exog.dates)].to_numpy()
    test_prev_close_hybrid_no_exog = prev_close_lookup.loc[pd.to_datetime(test_residual_no_exog.dates)].to_numpy()

    hybrid_val_log_return_preds = [val_prophet_log_returns + preds for preds in hybrid_val_residual_return_preds]
    hybrid_test_log_return_preds = [test_prophet_log_returns + preds for preds in hybrid_test_residual_return_preds]
    hybrid_no_exog_val_log_return_preds = [val_prophet_log_returns_no_exog + preds for preds in no_exog_val_residual_return_preds]
    hybrid_no_exog_test_log_return_preds = [test_prophet_log_returns_no_exog + preds for preds in no_exog_test_residual_return_preds]

    hybrid_val_price_preds = [_returns_to_prices(val_prev_close_hybrid, preds) for preds in hybrid_val_log_return_preds]
    hybrid_test_price_preds = [_returns_to_prices(test_prev_close_hybrid, preds) for preds in hybrid_test_log_return_preds]
    hybrid_no_exog_val_price_preds = [_returns_to_prices(val_prev_close_hybrid_no_exog, preds) for preds in hybrid_no_exog_val_log_return_preds]
    hybrid_no_exog_test_price_preds = [_returns_to_prices(test_prev_close_hybrid_no_exog, preds) for preds in hybrid_no_exog_test_log_return_preds]

    predictions.loc[predictions["date"].isin(val_residual.dates), "hybrid_log_return_pred"] = _average_seed_predictions(hybrid_val_log_return_preds)
    predictions.loc[predictions["date"].isin(test_residual.dates), "hybrid_log_return_pred"] = _average_seed_predictions(hybrid_test_log_return_preds)
    predictions.loc[predictions["date"].isin(val_residual.dates), "hybrid_pred"] = _average_seed_predictions(hybrid_val_price_preds)
    predictions.loc[predictions["date"].isin(test_residual.dates), "hybrid_pred"] = _average_seed_predictions(hybrid_test_price_preds)
    predictions.loc[predictions["date"].isin(val_residual_no_exog.dates), "hybrid_no_exog_log_return_pred"] = _average_seed_predictions(hybrid_no_exog_val_log_return_preds)
    predictions.loc[predictions["date"].isin(test_residual_no_exog.dates), "hybrid_no_exog_log_return_pred"] = _average_seed_predictions(hybrid_no_exog_test_log_return_preds)
    predictions.loc[predictions["date"].isin(val_residual_no_exog.dates), "hybrid_no_exog_pred"] = _average_seed_predictions(hybrid_no_exog_val_price_preds)
    predictions.loc[predictions["date"].isin(test_residual_no_exog.dates), "hybrid_no_exog_pred"] = _average_seed_predictions(hybrid_no_exog_test_price_preds)

    metric_rows: list[dict[str, object]] = []
    val_frame = predictions[predictions["date"].isin(splits.val["date"])].copy()
    test_frame = predictions[predictions["date"].isin(splits.test["date"])].copy()

    for split_name, frame in (("val", val_frame), ("test", test_frame)):
        metric_rows.extend(_baseline_metric_rows(frame, split_name, "naive_pred", "naive"))
        metric_rows.extend(_baseline_metric_rows(frame, split_name, "prophet_pred", "prophet"))

    metric_rows.extend(
        _collect_seed_metrics(
            base_dataset.loc[base_dataset["date"].isin(val_direct.dates), "close"].to_numpy(),
            direct_val_price_preds,
            "val",
            "lstm",
            config.seeds,
        )
    )
    metric_rows.extend(
        _collect_seed_metrics(
            base_dataset.loc[base_dataset["date"].isin(test_direct.dates), "close"].to_numpy(),
            direct_test_price_preds,
            "test",
            "lstm",
            config.seeds,
        )
    )
    metric_rows.extend(
        _collect_seed_metrics(
            base_dataset.loc[base_dataset["date"].isin(val_residual.dates), "close"].to_numpy(),
            hybrid_val_price_preds,
            "val",
            "prophet_lstm",
            config.seeds,
        )
    )
    metric_rows.extend(
        _collect_seed_metrics(
            base_dataset.loc[base_dataset["date"].isin(test_residual.dates), "close"].to_numpy(),
            hybrid_test_price_preds,
            "test",
            "prophet_lstm",
            config.seeds,
        )
    )
    metric_rows.extend(
        _collect_seed_metrics(
            base_dataset.loc[base_dataset["date"].isin(val_residual_no_exog.dates), "close"].to_numpy(),
            hybrid_no_exog_val_price_preds,
            "val",
            "prophet_lstm_no_exog",
            config.seeds,
        )
    )
    metric_rows.extend(
        _collect_seed_metrics(
            base_dataset.loc[base_dataset["date"].isin(test_residual_no_exog.dates), "close"].to_numpy(),
            hybrid_no_exog_test_price_preds,
            "test",
            "prophet_lstm_no_exog",
            config.seeds,
        )
    )

    metric_df = pd.DataFrame(metric_rows)
    save_dataframe(metric_df, output_dir / "model_metrics.csv")
    save_dataframe(predictions, output_dir / "predictions.csv")

    threshold_val_intraday = val_frame[["date", "open", "close", "hybrid_pred"]].rename(columns={"hybrid_pred": "pred_close"})
    best_threshold_intraday, threshold_scan_intraday = select_best_threshold(
        threshold_val_intraday,
        thresholds=config.threshold_grid,
        fee=config.fee,
        slippage=config.slippage,
        initial_capital=config.initial_capital,
        risk_free_rate=config.risk_free_rate,
        entry_col="open",
        direction="long_short",
        min_trades=10,
    )
    threshold_scan_intraday["mode"] = "intraday"

    threshold_val_aligned = val_frame[["date", "prev_close", "close", "hybrid_pred"]].rename(columns={"hybrid_pred": "pred_close"})
    best_threshold_aligned, threshold_scan_aligned = select_best_threshold(
        threshold_val_aligned,
        thresholds=config.threshold_grid,
        fee=config.fee,
        slippage=config.slippage,
        initial_capital=config.initial_capital,
        risk_free_rate=config.risk_free_rate,
        entry_col="prev_close",
        direction="long_short",
        min_trades=5,
    )
    threshold_scan_aligned["mode"] = "close_to_close"
    save_dataframe(pd.concat([threshold_scan_intraday, threshold_scan_aligned], ignore_index=True), output_dir / "threshold_search.csv")

    test_bt_intraday = test_frame[["date", "open", "close", "hybrid_pred"]].rename(columns={"hybrid_pred": "pred_close"})
    hybrid_bt_intraday, hybrid_metrics_intraday = run_backtest(
        test_bt_intraday,
        fee=config.fee,
        slippage=config.slippage,
        threshold=best_threshold_intraday,
        initial_capital=config.initial_capital,
        risk_free_rate=config.risk_free_rate,
        entry_col="open",
        direction="long_short",
    )
    hybrid_metrics_intraday["mode"] = "intraday"

    test_bt_aligned = test_frame[["date", "prev_close", "close", "hybrid_pred"]].rename(columns={"hybrid_pred": "pred_close"})
    hybrid_bt_aligned, hybrid_metrics_aligned = run_backtest(
        test_bt_aligned,
        fee=config.fee,
        slippage=config.slippage,
        threshold=best_threshold_aligned,
        initial_capital=config.initial_capital,
        risk_free_rate=config.risk_free_rate,
        entry_col="prev_close",
        direction="long_short",
    )
    hybrid_metrics_aligned["mode"] = "close_to_close"

    aligned_test_intraday = test_frame.loc[test_frame["date"].isin(hybrid_bt_intraday["date"])].reset_index(drop=True)
    equity_curves_intraday = pd.DataFrame({"date": hybrid_bt_intraday["date"]})
    equity_curves_intraday["prophet_lstm"] = hybrid_bt_intraday["equity"].to_numpy()
    equity_curves_intraday["long_only"] = buy_and_hold_equity(aligned_test_intraday, config.initial_capital, entry_col="open").to_numpy()
    equity_curves_intraday["flat"] = flat_equity(aligned_test_intraday, config.initial_capital).to_numpy()
    equity_curves_intraday["random"] = random_signal_equity(aligned_test_intraday, seed=config.seeds[0], initial_capital=config.initial_capital, entry_col="open").to_numpy()

    aligned_test_close = test_frame.loc[test_frame["date"].isin(hybrid_bt_aligned["date"])].reset_index(drop=True)
    equity_curves_aligned = pd.DataFrame({"date": hybrid_bt_aligned["date"]})
    equity_curves_aligned["prophet_lstm"] = hybrid_bt_aligned["equity"].to_numpy()
    equity_curves_aligned["long_only"] = buy_and_hold_equity(aligned_test_close, config.initial_capital, entry_col="prev_close").to_numpy()
    equity_curves_aligned["flat"] = flat_equity(aligned_test_close, config.initial_capital).to_numpy()
    equity_curves_aligned["random"] = random_signal_equity(aligned_test_close, seed=config.seeds[0], initial_capital=config.initial_capital, entry_col="prev_close").to_numpy()

    backtest_rows = [
        {"strategy": "prophet_lstm", **hybrid_metrics_intraday},
        {"strategy": "prophet_lstm", **hybrid_metrics_aligned},
    ]
    backtest_rows.extend(_benchmark_rows("intraday", equity_curves_intraday[["date", "long_only", "flat", "random"]], config.initial_capital, config.risk_free_rate, best_threshold_intraday))
    backtest_rows.extend(_benchmark_rows("close_to_close", equity_curves_aligned[["date", "long_only", "flat", "random"]], config.initial_capital, config.risk_free_rate, best_threshold_aligned))

    save_dataframe(pd.DataFrame(backtest_rows), output_dir / "backtest_metrics.csv")
    save_dataframe(hybrid_bt_intraday, output_dir / "hybrid_backtest_intraday.csv")
    save_dataframe(hybrid_bt_aligned, output_dir / "hybrid_backtest_close_to_close.csv")
    save_dataframe(equity_curves_intraday, output_dir / "equity_curves_intraday.csv")
    save_dataframe(equity_curves_aligned, output_dir / "equity_curves_close_to_close.csv")

    sensitivity_intraday = sensitivity_analysis(
        test_bt_intraday,
        thresholds=config.threshold_grid,
        fees=config.fee_grid,
        slippages=config.slippage_grid,
        initial_capital=config.initial_capital,
        risk_free_rate=config.risk_free_rate,
        entry_col="open",
        direction="long_short",
    )
    sensitivity_intraday["mode"] = "intraday"
    sensitivity_aligned = sensitivity_analysis(
        test_bt_aligned,
        thresholds=config.threshold_grid,
        fees=config.fee_grid,
        slippages=config.slippage_grid,
        initial_capital=config.initial_capital,
        risk_free_rate=config.risk_free_rate,
        entry_col="prev_close",
        direction="long_short",
    )
    sensitivity_aligned["mode"] = "close_to_close"
    save_dataframe(pd.concat([sensitivity_intraday, sensitivity_aligned], ignore_index=True), output_dir / "sensitivity_analysis.csv")

    if config.make_plots:
        save_price_prediction_plot(test_frame, plots_dir / "test_predictions.png", "Gold Price Prediction on Test Split")
        save_residual_histogram(test_stage_df, plots_dir / "residual_histogram.png")
        save_metric_bar_plot(metric_df, plots_dir / "model_metrics_test.png", split="test")
        save_equity_curve_plot(equity_curves_intraday, plots_dir / "equity_curves_intraday.png")
        save_drawdown_plot(equity_curves_intraday, plots_dir / "drawdown_curves_intraday.png")
        save_equity_curve_plot(equity_curves_aligned, plots_dir / "equity_curves_close_to_close.png")
        save_drawdown_plot(equity_curves_aligned, plots_dir / "drawdown_curves_close_to_close.png")
