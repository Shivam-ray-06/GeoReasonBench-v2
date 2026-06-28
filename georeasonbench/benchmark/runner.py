"""Batch benchmark runner with checkpoint-friendly JSON output."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from georeasonbench.benchmark.base_model import BaseVisionLanguageModel, NumericTextBaseline, SymbolicOracleModel
from georeasonbench.benchmark.evaluator import Evaluator
from georeasonbench.generator.pipeline import load_dataset


MODEL_REGISTRY = {
    "oracle": SymbolicOracleModel,
    "symbolic_oracle": SymbolicOracleModel,
    "text_baseline": NumericTextBaseline,
}


class BenchmarkRunner:
    def __init__(self, model: BaseVisionLanguageModel, evaluator: Evaluator | None = None):
        self.model = model
        self.evaluator = evaluator or Evaluator()

    def run(self, problems: Iterable[dict], output_path: str | Path | None = None, limit: int | None = None) -> dict:
        selected = list(problems)
        if limit is not None:
            selected = selected[:limit]

        responses = []
        for problem in selected:
            metadata = dict(problem)
            response = self.model.predict(problem.get("diagram_path"), problem["question"], metadata)
            responses.append(response)

        metrics = self.evaluator.evaluate(selected, responses)
        payload = {
            "model": self.model.name,
            "metrics": {key: value for key, value in metrics.items() if key != "rows"},
            "rows": metrics["rows"],
            "responses": [response.to_dict() for response in responses],
        }

        if output_path is not None:
            output = Path(output_path)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        return payload


def load_model(name: str) -> BaseVisionLanguageModel:
    try:
        return MODEL_REGISTRY[name]()
    except KeyError as exc:
        available = ", ".join(sorted(MODEL_REGISTRY))
        raise ValueError(f"Unknown model {name!r}. Available models: {available}") from exc


def run_from_files(dataset_path: str | Path, model_name: str, output_path: str | Path, limit: int | None = None) -> dict:
    model = load_model(model_name)
    runner = BenchmarkRunner(model)
    return runner.run(load_dataset(dataset_path), output_path=output_path, limit=limit)
