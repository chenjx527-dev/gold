from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


@dataclass(slots=True)
class CheckResult:
    name: str
    ok: bool
    detail: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run preflight checks before full training.")
    parser.add_argument("--start-date", default="2015-01-01")
    parser.add_argument("--end-date", default=None)
    parser.add_argument("--output-dir", default=str(ROOT / "artifacts"))
    parser.add_argument("--window-size", type=int, default=60)
    return parser.parse_args()


def check_python() -> CheckResult:
    version = sys.version_info
    ok = (version.major, version.minor) >= (3, 11)
    detail = f"Python {version.major}.{version.minor}.{version.micro}"
    if not ok:
        detail += " (requires >= 3.11)"
    return CheckResult("python_version", ok, detail)


def check_venv() -> CheckResult:
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    detail = f"sys.prefix={sys.prefix}"
    if not in_venv:
        detail += " (not running inside a virtual environment)"
    return CheckResult("virtualenv", in_venv, detail)


def check_imports() -> list[CheckResult]:
    modules = ["numpy", "pandas", "sklearn", "matplotlib", "yfinance", "prophet", "torch"]
    results: list[CheckResult] = []
    for name in modules:
        try:
            mod = __import__(name)
            version = getattr(mod, "__version__", "unknown")
            results.append(CheckResult(f"import_{name}", True, f"{name} {version}"))
        except Exception as exc:
            results.append(CheckResult(f"import_{name}", False, f"{name} import failed: {exc}"))
    return results


def check_torch_device() -> CheckResult:
    try:
        import torch
    except Exception as exc:
        return CheckResult("torch_device", False, f"torch unavailable: {exc}")

    if torch.cuda.is_available():
        detail = f"CUDA available: {torch.cuda.get_device_name(0)}"
    else:
        detail = "CUDA unavailable, training will run on CPU"
    return CheckResult("torch_device", True, detail)


def check_output_dir(path: Path) -> CheckResult:
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".preflight_write_test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return CheckResult("output_dir", True, str(path))
    except Exception as exc:
        return CheckResult("output_dir", False, f"{path}: {exc}")


def check_data_pipeline(start_date: str, end_date: str | None, window_size: int) -> list[CheckResult]:
    from gold_forecasting.data import prepare_dataset, split_dataset

    results: list[CheckResult] = []
    try:
        dataset = prepare_dataset(start_date, end_date)
        results.append(
            CheckResult(
                "dataset_download",
                True,
                f"rows={len(dataset)}, range={dataset['date'].min().date()} -> {dataset['date'].max().date()}",
            )
        )
    except Exception as exc:
        return [CheckResult("dataset_download", False, f"download/prepare failed: {exc}")]

    required_columns = {
        "date",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "dxy",
        "vix",
        "silver",
        "oil",
        "gold_return",
        "lag_1",
        "lag_5",
        "roll_mean_7",
        "roll_vol_30",
    }
    missing = sorted(required_columns.difference(dataset.columns))
    results.append(
        CheckResult(
            "dataset_columns",
            not missing,
            "all required columns present" if not missing else f"missing columns: {', '.join(missing)}",
        )
    )

    enough_rows = len(dataset) > (window_size + 100)
    results.append(
        CheckResult(
            "dataset_size",
            enough_rows,
            f"rows={len(dataset)}, window_size={window_size}",
        )
    )

    try:
        splits = split_dataset(dataset)
        results.append(
            CheckResult(
                "time_split",
                True,
                f"train={len(splits.train)}, val={len(splits.val)}, test={len(splits.test)}",
            )
        )
    except Exception as exc:
        results.append(CheckResult("time_split", False, f"split failed: {exc}"))

    null_ratio = dataset[["dxy", "vix", "silver", "oil"]].isna().mean().max()
    results.append(
        CheckResult(
            "factor_alignment",
            float(null_ratio) == 0.0,
            f"max_null_ratio={null_ratio:.4f}",
        )
    )
    return results


def render(results: list[CheckResult]) -> int:
    failures = [result for result in results if not result.ok]
    for result in results:
        status = "OK" if result.ok else "FAIL"
        print(f"[{status}] {result.name}: {result.detail}")
    if failures:
        print(f"\nPreflight finished with {len(failures)} failing checks.")
        return 1
    print("\nPreflight finished successfully. Full training can proceed.")
    return 0


def main() -> None:
    args = parse_args()
    results: list[CheckResult] = []
    results.append(check_python())
    results.append(check_venv())
    results.extend(check_imports())
    results.append(check_torch_device())
    results.append(check_output_dir(Path(args.output_dir)))
    results.extend(check_data_pipeline(args.start_date, args.end_date, args.window_size))
    raise SystemExit(render(results))


if __name__ == "__main__":
    main()
