from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class PipelineConfig:
    start_date: str = "2015-01-01"
    end_date: str | None = None
    output_dir: Path = Path("artifacts")
    window_size: int = 60
    epochs: int = 100
    batch_size: int = 32
    learning_rate: float = 1e-3
    train_ratio: float = 0.70
    val_ratio: float = 0.15
    dropout: float = 0.20
    hidden_sizes: tuple[int, int] = (64, 32)
    patience: int = 10
    seeds: list[int] = field(default_factory=lambda: [7, 21, 42])
    threshold_grid: tuple[float, ...] = (0.003, 0.005, 0.008, 0.010)
    fee_grid: tuple[float, ...] = (0.0005, 0.0010)
    slippage_grid: tuple[float, ...] = (0.0002, 0.0005)
    fee: float = 0.0005
    slippage: float = 0.0002
    initial_capital: float = 100_000.0
    risk_free_rate: float = 0.03
    make_plots: bool = True
