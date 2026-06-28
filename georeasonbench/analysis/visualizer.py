"""Lightweight result visualization utilities.

The core project avoids mandatory plotting dependencies. These helpers emit CSV
and Markdown tables that can be pasted into a paper or rendered by notebooks.
"""

from __future__ import annotations

import csv
from pathlib import Path


class ResultVisualizer:
    def accuracy_table_markdown(self, metrics: dict) -> str:
        lines = ["| Slice | Accuracy |", "|---|---:|"]
        lines.append(f"| Overall | {metrics.get('accuracy', 0.0):.3f} |")
        for category, score in metrics.get("by_category", {}).items():
            lines.append(f"| Category: {category} | {score:.3f} |")
        for difficulty, score in metrics.get("by_difficulty", {}).items():
            lines.append(f"| Difficulty: {difficulty} | {score:.3f} |")
        return "\n".join(lines)

    def write_rows_csv(self, rows: list[dict], output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        fieldnames = sorted({key for row in rows for key in row})
        with output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        return output
