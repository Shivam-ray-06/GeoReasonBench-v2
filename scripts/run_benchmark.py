#!/usr/bin/env python3
"""Run a benchmark model against a generated dataset."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from georeasonbench.benchmark.runner import run_from_files


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="data/generated/dataset.jsonl", help="Dataset JSONL path or generated dataset directory")
    parser.add_argument("--model", default="oracle", help="Model name: oracle or text_baseline")
    parser.add_argument("--output", default="results/benchmark_oracle.json", help="Output JSON path")
    parser.add_argument("--limit", type=int, default=None, help="Optional number of examples")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    payload = run_from_files(args.dataset, args.model, args.output, limit=args.limit)
    metrics = payload["metrics"]
    print(f"Model: {payload['model']}")
    print(f"Accuracy: {metrics['accuracy']:.3f} ({metrics['correct']}/{metrics['total']})")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
