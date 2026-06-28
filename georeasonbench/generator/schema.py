"""Serializable schema for generated benchmark problems."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from georeasonbench.generator.primitives import Primitive, Relationship, primitive_to_dict


@dataclass
class Scene:
    scene_id: str
    primitives: list[Primitive]
    relationships: list[Relationship] = field(default_factory=list)
    annotations: dict[str, Any] = field(default_factory=dict)
    style: str = "clean"

    def to_dict(self) -> dict[str, Any]:
        return {
            "scene_id": self.scene_id,
            "style": self.style,
            "primitives": [primitive_to_dict(item) for item in self.primitives],
            "relationships": [relationship.__dict__ for relationship in self.relationships],
            "annotations": self.annotations,
        }


@dataclass
class SolutionTrace:
    answer: str
    steps: list[str]
    numeric_answer: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "answer": self.answer,
            "numeric_answer": self.numeric_answer,
            "steps": self.steps,
        }


@dataclass
class GeneratedProblem:
    problem_id: str
    difficulty: int
    category: str
    question: str
    answer: str
    answer_type: str
    solution: SolutionTrace
    scene: Scene
    diagram_path: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "problem_id": self.problem_id,
            "difficulty": self.difficulty,
            "category": self.category,
            "question": self.question,
            "answer": self.answer,
            "answer_type": self.answer_type,
            "solution": self.solution.to_dict(),
            "scene": self.scene.to_dict(),
            "diagram_path": self.diagram_path,
            "metadata": self.metadata,
        }


def problems_to_jsonable(problems: Iterable[GeneratedProblem]) -> list[dict[str, Any]]:
    return [problem.to_dict() for problem in problems]
