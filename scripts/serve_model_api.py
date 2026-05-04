from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve the gold forecasting model API.")
    parser.add_argument("--model-dir", default=str(ROOT / "artifacts_model"))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    os.environ["GOLD_MODEL_DIR"] = args.model_dir
    import uvicorn

    uvicorn.run("gold_forecasting.api:app", host=args.host, port=args.port, reload=False)


if __name__ == "__main__":
    main()
