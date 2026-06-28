"""Automated failure-mode classification for geometry benchmark results."""

from __future__ import annotations

import re


class FailureTaxonomy:
    failure_modes = {
        "visual_grounding": "Misread or ignored labels, shapes, or diagram structure.",
        "theorem_selection": "Selected the wrong geometric theorem.",
        "computational": "Reasoning path is plausible but arithmetic is wrong.",
        "reasoning_chain_break": "Started correctly but did not complete the chain.",
        "hallucinated_constraint": "Invented a property not present in the problem.",
        "auxiliary_construction_blindness": "Missed an implied helper construction.",
        "correct": "Answer is correct within evaluator tolerance.",
    }

    def classify(self, row: dict, reasoning_trace: str = "") -> str:
        if row.get("correct"):
            return "correct"

        trace = reasoning_trace.lower()
        predicted = str(row.get("predicted", "")).lower()
        expected = str(row.get("expected", "")).lower()

        if any(term in trace for term in ["parallel", "corresponding", "alternate"]) and row.get("category") != "spatial_relationships":
            return "theorem_selection"
        if any(term in trace for term in ["assume", "looks like", "probably", "appears"]) or "given" in predicted and "given" not in expected:
            return "hallucinated_constraint"
        if self._has_numbers(predicted) and self._has_numbers(expected):
            return "computational"
        if row.get("category") in {"angle_computation", "spatial_relationships"} and not self._has_numbers(predicted):
            return "visual_grounding"
        if row.get("category") == "multi_step_reasoning":
            return "reasoning_chain_break"
        return "visual_grounding"

    def summarize(self, rows: list[dict], responses: list[dict] | None = None) -> dict[str, int]:
        counts = {mode: 0 for mode in self.failure_modes}
        responses = responses or [{} for _ in rows]
        for row, response in zip(rows, responses):
            mode = self.classify(row, str(response.get("reasoning_trace", "")))
            counts[mode] = counts.get(mode, 0) + 1
        return counts

    def _has_numbers(self, text: str) -> bool:
        return bool(re.search(r"-?\d+(?:\.\d+)?", text))
