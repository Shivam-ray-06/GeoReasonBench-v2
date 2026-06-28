#!/usr/bin/env python3
"""Generate a synthetic GeoReasonBench dataset."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from georeasonbench import DatasetGenerator


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=25, help="Number of problems to generate")
    parser.add_argument("--output-dir", default="data/generated", help="Output dataset directory")
    parser.add_argument("--difficulty", default="mixed", help="'mixed' or an integer from 1 to 5")
    parser.add_argument("--categories", default="all", help="'all' or comma-separated category names")
    parser.add_argument("--seed", type=int, default=7, help="Random seed")
    parser.add_argument("--no-render", action="store_true", help="Skip SVG diagram rendering")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    categories = args.categories if args.categories == "all" else [item.strip() for item in args.categories.split(",") if item.strip()]
    generator = DatasetGenerator(seed=args.seed)
    problems = generator.generate(
        n=args.n,
        output_dir=args.output_dir,
        difficulty=args.difficulty,
        categories=categories,
        render=not args.no_render,
    )
    print(f"Generated {len(problems)} problems in {args.output_dir}")


if __name__ == "__main__":
    main()
