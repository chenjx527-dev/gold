# 正式训练前检查清单

## 1. 环境准备

- 进入项目目录：`E:\BiShe`
- 激活虚拟环境：`.\.venv\Scripts\Activate.ps1`
- 如果还没装依赖，先执行：`powershell -ExecutionPolicy Bypass -File .\scripts\bootstrap.ps1`
- 推荐解释器顺序：`Python 3.13 > 3.11 > 3.14`
- `bootstrap.ps1` 会在检测到 NVIDIA GPU 时自动安装 CUDA 版 PyTorch

## 2. 预检命令

先运行预检脚本，确认依赖、输出目录、Yahoo Finance 数据下载和时间切分都正常：

```powershell
.\.venv\Scripts\python.exe .\scripts\preflight_check.py --start-date 2015-01-01 --output-dir .\artifacts
```

看到 `Preflight finished successfully` 再开始正式训练。

## 3. 正式训练命令

推荐先跑标准版：

```powershell
.\.venv\Scripts\python.exe .\scripts\run_pipeline.py --start-date 2015-01-01 --output-dir .\artifacts --epochs 100 --batch-size 32
```

如果你想保留不同实验结果，建议按版本区分输出目录：

```powershell
.\.venv\Scripts\python.exe .\scripts\run_pipeline.py --start-date 2015-01-01 --output-dir .\artifacts_v1 --epochs 100 --batch-size 32
```

## 4. 训练后应得到的文件

- `clean_dataset.csv`
- `predictions.csv`
- `model_metrics.csv`
- `threshold_search.csv`
- `backtest_metrics.csv`
- `sensitivity_analysis.csv`
- `equity_curves_intraday.csv`
- `equity_curves_close_to_close.csv`
- `hybrid_backtest_intraday.csv`
- `hybrid_backtest_close_to_close.csv`
- `plots/` 下的论文图表

## 5. 常见问题

- `No data returned for symbol ...`
  通常是网络或 Yahoo Finance 临时不可用，稍后重试。

- `prophet is required` 或 `torch is required`
  说明当前没有进入 `.venv`，或者依赖安装不完整。

- 训练很慢
  当前默认会对 LSTM 相关模型跑 3 个随机种子，CPU 机器会比较慢，先别把 `epochs` 设太大。

- 结果很差
  先确认这是不是 smoke test 或低 epoch 试跑；正式实验通常还需要调整起始日期、epoch、窗口长度和特征设计。

- 图表没有生成
  检查运行时是否加了 `--skip-plots`。
