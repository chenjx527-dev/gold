# 黄金价格预测与量化交易毕设项目

本项目实现一条围绕 `GC=F` 日频黄金期货的完整研究链路：

- 数据采集与特征工程
- Prophet 基准预测
- LSTM 单模型预测
- Prophet-LSTM 残差修正预测
- 误差评估、消融实验与量化回测
- 图表和论文产物导出

## 环境建议

- Python 3.13 优先
- 如果机器上没有 3.13，优先使用 3.11，再考虑 3.14
- `bootstrap.ps1` 会自动检测 NVIDIA GPU，并安装对应的 PyTorch 版本

## 快速开始

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\bootstrap.ps1
.\.venv\Scripts\Activate.ps1
python .\scripts\run_pipeline.py --start-date 2015-01-01 --output-dir .\artifacts
```

## 默认输出

- `artifacts/clean_dataset.csv`
- `artifacts/predictions.csv`
- `artifacts/model_metrics.csv`
- `artifacts/backtest_metrics.csv`
- `artifacts/threshold_search.csv`
- `artifacts/sensitivity_analysis.csv`
- `artifacts/equity_curves_intraday.csv`
- `artifacts/equity_curves_close_to_close.csv`
- `artifacts/hybrid_backtest_intraday.csv`
- `artifacts/hybrid_backtest_close_to_close.csv`
- `artifacts/plots/`

## 回测说明

- `intraday` 表示 `open -> close` 的日内策略
- `close_to_close` 表示 `prev_close -> close` 的隔夜到收盘策略
- 当前项目的预测目标更贴近 `close_to_close`，因此该口径更值得作为论文主结果分析

## 训练前建议

- 先运行 `python .\scripts\preflight_check.py --start-date 2015-01-01 --output-dir .\artifacts`
- 详细步骤见 `TRAINING_CHECKLIST.md`
