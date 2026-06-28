"""Generate a compact research report from benchmark results."""

from __future__ import annotations

import json
from pathlib import Path

from georeasonbench.analysis.failure_taxonomy import FailureTaxonomy
from georeasonbench.analysis.visualizer import ResultVisualizer


class ReportGenerator:
    def __init__(self):
        self.taxonomy = FailureTaxonomy()
        self.visualizer = ResultVisualizer()

    def generate_markdown(self, benchmark_payload: dict, output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        metrics = benchmark_payload.get("metrics", {})
        rows = benchmark_payload.get("rows", [])
        responses = benchmark_payload.get("responses", [])
        failures = self.taxonomy.summarize(rows, responses)

        lines = [
            "# GeoReasonBench Report",
            "",
            f"Model: `{benchmark_payload.get('model', 'unknown')}`",
            "",
            "## Accuracy",
            "",
            self.visualizer.accuracy_table_markdown(metrics),
            "",
            "## Failure Taxonomy",
            "",
            "| Failure Mode | Count |",
            "|---|---:|",
        ]
        for mode, count in failures.items():
            lines.append(f"| {mode} | {count} |")
        lines.extend(
            [
                "",
                "## Notes",
                "",
                "This report is generated from structured benchmark output. Use the rows JSON for deeper manual review.",
            ]
        )
        output.write_text("\n".join(lines), encoding="utf-8")
        return output

    def generate_from_file(self, result_path: str | Path, output_path: str | Path) -> Path:
        payload = json.loads(Path(result_path).read_text(encoding="utf-8"))
        return self.generate_markdown(payload, output_path)
