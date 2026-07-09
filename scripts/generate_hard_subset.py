#!/usr/bin/env python3
"""Generate a synthetic GeoReasonBench dataset containing only hard evaluation problems."""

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
    parser.add_argument("--n", type=int, default=50, help="Number of problems to generate")
    parser.add_argument("--output-dir", default="data/hard_subset", help="Output dataset directory")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--no-render", action="store_true", help="Skip SVG diagram rendering")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    # Hard categories include advanced rules and multi step reasoning
    categories = ["advanced_rules", "multi_step_reasoning"]
    generator = DatasetGenerator(seed=args.seed)
    
    # Generate problems
    # Set difficulty=4 to ensure we hit the advanced templates
    problems = generator.generate(
        n=args.n,
        output_dir=args.output_dir,
        difficulty=4,
        categories=categories,
        render=not args.no_render,
    )
    
    print(f"Generated {len(problems)} hard problems in {args.output_dir}")
    print("This subset is recommended for advanced VLM evaluation (e.g. GPT-4o, Gemini, LLaVA).")


if __name__ == "__main__":
    main()
