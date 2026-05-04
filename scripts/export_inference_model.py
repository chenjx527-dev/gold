from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from gold_forecasting.config import PipelineConfig
from gold_forecasting.inference import export_inference_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export a Prophet-LSTM inference bundle.")
    parser.add_argument("--dataset-csv", default=str(ROOT / "artifacts_run_preview" / "clean_dataset.csv"))
    parser.add_argument("--model-dir", default=str(ROOT / "artifacts_model"))
    parser.add_argument("--output-dir", default=str(ROOT / "artifacts_model_export"))
    parser.add_argument("--window-size", type=int, default=60)
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = PipelineConfig(
        output_dir=Path(args.output_dir),
        window_size=args.window_size,
        epochs=args.epochs,
        batch_size=args.batch_size,
        seeds=[args.seed],
        make_plots=False,
    )
    dataset_csv = Path(args.dataset_csv)
    export_inference_model(
        config=config,
        model_dir=Path(args.model_dir),
        dataset_csv=dataset_csv if dataset_csv.exists() else None,
        seed=args.seed,
    )
    print(f"Exported inference model to {args.model_dir}")


if __name__ == "__main__":
    main()
