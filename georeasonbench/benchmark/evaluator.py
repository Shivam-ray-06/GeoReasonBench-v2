"""Scoring utilities for model responses."""

from __future__ import annotations

import math
import re
from collections import defaultdict
from typing import Iterable

from georeasonbench.benchmark.base_model import ModelResponse


class Evaluator:
    def __init__(self, absolute_tolerance: float = 0.05, relative_tolerance: float = 0.01):
        self.absolute_tolerance = absolute_tolerance
        self.relative_tolerance = relative_tolerance

    def score_response(self, expected: dict, response: ModelResponse | dict) -> dict:
        answer_type = expected.get("answer_type", "numeric")
        predicted = response.answer if isinstance(response, ModelResponse) else str(response.get("answer", ""))
        expected_answer = str(expected.get("answer", expected.get("solution", {}).get("answer", "")))

        if answer_type == "numeric":
            expected_value = expected.get("solution", {}).get("numeric_answer")
            if expected_value is None:
                expected_value = self._extract_number(expected_answer)
            predicted_value = self._extract_number(predicted)
            correct = self._numeric_match(expected_value, predicted_value)
            error = None if expected_value is None or predicted_value is None else abs(float(expected_value) - float(predicted_value))
        elif answer_type == "boolean":
            correct = self._normalize_bool(expected_answer) == self._normalize_bool(predicted)
            error = None
        else:
            correct = self._normalize_text(expected_answer) == self._normalize_text(predicted)
            error = None

        return {
            "problem_id": expected.get("problem_id"),
            "category": expected.get("category"),
            "difficulty": expected.get("difficulty"),
            "correct": bool(correct),
            "error": error,
            "expected": expected_answer,
            "predicted": predicted,
        }

    def evaluate(self, problems: Iterable[dict], responses: Iterable[ModelResponse | dict]) -> dict:
        rows = [self.score_response(problem, response) for problem, response in zip(problems, responses)]
        total = len(rows)
        correct = sum(1 for row in rows if row["correct"])
        by_category = self._group_accuracy(rows, "category")
        by_difficulty = self._group_accuracy(rows, "difficulty")
        return {
            "total": total,
            "correct": correct,
            "accuracy": correct / total if total else 0.0,
            "by_category": by_category,
            "by_difficulty": by_difficulty,
            "geometric_reasoning_consistency": self.geometric_reasoning_consistency(rows),
            "rows": rows,
        }

    def geometric_reasoning_consistency(self, rows: list[dict]) -> float:
        """A simple consistency proxy: correct answers among comparable rows."""

        if not rows:
            return 0.0
        category_groups: dict[str, list[dict]] = defaultdict(list)
        for row in rows:
            category_groups[str(row.get("category"))].append(row)
        scores = []
        for group in category_groups.values():
            if len(group) == 1:
                scores.append(1.0 if group[0]["correct"] else 0.0)
            else:
                scores.append(sum(1 for row in group if row["correct"]) / len(group))
        return sum(scores) / len(scores) if scores else 0.0

    def _group_accuracy(self, rows: list[dict], key: str) -> dict[str, float]:
        grouped: dict[str, list[dict]] = defaultdict(list)
        for row in rows:
            grouped[str(row.get(key))].append(row)
        return {
            group: sum(1 for row in group_rows if row["correct"]) / len(group_rows)
            for group, group_rows in sorted(grouped.items())
        }

    def _numeric_match(self, expected: float | None, predicted: float | None) -> bool:
        if expected is None or predicted is None:
            return False
        tolerance = max(self.absolute_tolerance, abs(float(expected)) * self.relative_tolerance)
        return math.isclose(float(expected), float(predicted), abs_tol=tolerance, rel_tol=self.relative_tolerance)

    def _extract_number(self, value: str | float | int | None) -> float | None:
        if value is None:
            return None
        if isinstance(value, (int, float)):
            return float(value)
        match = re.search(r"-?\d+(?:\.\d+)?", value)
        return float(match.group(0)) if match else None

    def _normalize_bool(self, value: str) -> bool | None:
        normalized = value.strip().lower()
        if normalized in {"true", "yes", "parallel", "correct"}:
            return True
        if normalized in {"false", "no", "not parallel", "incorrect"}:
            return False
        return None

    def _normalize_text(self, value: str) -> str:
        return re.sub(r"\s+", " ", value.strip().lower())
