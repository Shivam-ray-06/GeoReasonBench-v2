#!/usr/bin/env python3
"""Generate a Markdown report from benchmark results."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from georeasonbench.analysis.report_generator import ReportGenerator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", default="results/benchmark_oracle.json", help="Benchmark result JSON")
    parser.add_argument("--output", default="reports/georeasonbench_report.md", help="Report path")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    path = ReportGenerator().generate_from_file(args.results, args.output)
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
