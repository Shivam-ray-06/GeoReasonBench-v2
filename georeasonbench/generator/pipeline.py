"""End-to-end dataset generation pipeline."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Iterable

from georeasonbench import cpp_bridge
from georeasonbench.generator.composer import SceneComposer
from georeasonbench.generator.question_gen import QuestionGenerator
from georeasonbench.generator.renderer import SVGRenderer
from georeasonbench.generator.schema import GeneratedProblem


DEFAULT_CATEGORIES = [
    "angle_computation",
    "length_distance",
    "spatial_relationships",
    "area_perimeter",
    "multi_step_reasoning",
]


class DatasetGenerator:
    def __init__(self, seed: int | None = 7):
        self.seed = seed
        self.random = random.Random(seed)
        self.composer = SceneComposer(seed=seed)
        self.question_generator = QuestionGenerator()
        self.renderer = SVGRenderer()

    def generate(
        self,
        n: int = 25,
        output_dir: str | Path = "data/generated",
        difficulty: int | str = "mixed",
        categories: Iterable[str] | str = "all",
        render: bool = True,
    ) -> list[GeneratedProblem]:
        output = Path(output_dir)
        diagrams_dir = output / "diagrams"
        output.mkdir(parents=True, exist_ok=True)
        if render:
            diagrams_dir.mkdir(parents=True, exist_ok=True)

        category_list = DEFAULT_CATEGORIES if categories == "all" else list(categories)
        problems: list[GeneratedProblem] = []

        for idx in range(n):
            problem_id = f"grb_{idx:05d}"
            scene_id = f"scene_{idx:05d}"
            selected_difficulty = self._difficulty_for_index(idx, difficulty)
            selected_category = category_list[idx % len(category_list)] if category_list else "all"
            scene = self.composer.compose(scene_id, selected_difficulty, selected_category)
            problem = self.question_generator.build(problem_id, scene)
            problem.metadata["cpp_accelerated"] = cpp_bridge.using_cpp()

            if render:
                diagram_path = diagrams_dir / f"{problem_id}.svg"
                self.renderer.render(scene, diagram_path)
                problem.diagram_path = str(diagram_path.relative_to(output))

            problems.append(problem)

        self._write_dataset(output, problems)
        return problems

    def _difficulty_for_index(self, idx: int, difficulty: int | str) -> int:
        if difficulty == "mixed":
            return (idx % 5) + 1
        value = int(difficulty)
        if not 1 <= value <= 5:
            raise ValueError("difficulty must be between 1 and 5 or 'mixed'")
        return value

    def _write_dataset(self, output: Path, problems: list[GeneratedProblem]) -> None:
        dataset_path = output / "dataset.jsonl"
        with dataset_path.open("w", encoding="utf-8") as handle:
            for problem in problems:
                handle.write(json.dumps(problem.to_dict(), sort_keys=True) + "\n")

        metadata = {
            "name": "GeoReasonBench",
            "version": "0.1.0",
            "problem_count": len(problems),
            "categories": sorted({problem.category for problem in problems}),
            "difficulty_tiers": sorted({problem.difficulty for problem in problems}),
            "diagram_format": "svg",
            "cpp_accelerated": cpp_bridge.using_cpp(),
            "license": "MIT",
        }
        (output / "metadata.json").write_text(json.dumps(metadata, indent=2, sort_keys=True), encoding="utf-8")

        splits = self._make_splits(problems)
        (output / "splits.json").write_text(json.dumps(splits, indent=2, sort_keys=True), encoding="utf-8")

    def _make_splits(self, problems: list[GeneratedProblem]) -> dict[str, list[str]]:
        ids = [problem.problem_id for problem in problems]
        train_end = max(1, int(len(ids) * 0.6))
        val_end = max(train_end, int(len(ids) * 0.8))
        return {
            "train": ids[:train_end],
            "val": ids[train_end:val_end],
            "test": ids[val_end:],
        }


def load_dataset(path: str | Path) -> list[dict]:
    dataset_path = Path(path)
    if dataset_path.is_dir():
        dataset_path = dataset_path / "dataset.jsonl"
    with dataset_path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]
