"""Rule-based geometry scene composer."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable

from georeasonbench.generator.primitives import Circle, Line, Point, Polygon, Relationship, Triangle
from georeasonbench.generator.schema import Scene


@dataclass(frozen=True)
class CompositionRule:
    name: str
    category: str
    min_difficulty: int
    builder: Callable[[str, int], Scene]


class SceneComposer:
    """Creates valid synthetic geometric scenes from deterministic rules."""

    def __init__(self, seed: int | None = None):
        self.random = random.Random(seed)
        self.rules = [
            CompositionRule("triangle_missing_angle", "angle_computation", 1, self._triangle_missing_angle),
            CompositionRule("right_triangle_hypotenuse", "length_distance", 1, self._right_triangle_hypotenuse),
            CompositionRule("parallel_transversal", "spatial_relationships", 2, self._parallel_transversal),
            CompositionRule("circle_area", "area_perimeter", 1, self._circle_area),
            CompositionRule("polygon_area", "multi_step_reasoning", 3, self._polygon_area),
        ]

    def compose(self, scene_id: str, difficulty: int = 1, category: str | None = None) -> Scene:
        candidates = [rule for rule in self.rules if rule.min_difficulty <= difficulty]
        if category and category != "all":
            candidates = [rule for rule in candidates if rule.category == category]
        if not candidates:
            raise ValueError(f"No composition rule for difficulty={difficulty}, category={category!r}")
        rule = self.random.choice(candidates)
        return rule.builder(scene_id, difficulty)

    def _triangle_missing_angle(self, scene_id: str, difficulty: int) -> Scene:
        angle_a = self.random.choice([35, 40, 45, 50, 55, 60, 65])
        angle_b = self.random.choice([45, 50, 55, 60, 65, 70])
        if angle_a + angle_b >= 150:
            angle_b = 45
        angle_c = 180 - angle_a - angle_b

        a = Point("A", 0.0, 0.0)
        b = Point("B", 5.0, 0.0)
        ray_len = 4.2
        c = Point("C", ray_len * math.cos(math.radians(angle_a)), ray_len * math.sin(math.radians(angle_a)))
        triangle = Triangle("ABC", a, b, c)

        return Scene(
            scene_id=scene_id,
            primitives=[triangle],
            annotations={
                "template": "triangle_missing_angle",
                "category": "angle_computation",
                "difficulty": difficulty,
                "known_angles": {"A": angle_a, "B": angle_b},
                "target_angle": "C",
                "angle_labels": {"A": angle_a, "B": angle_b, "C": "?"},
            },
        )

    def _right_triangle_hypotenuse(self, scene_id: str, difficulty: int) -> Scene:
        triples = [(3, 4, 5), (5, 12, 13), (6, 8, 10), (7, 24, 25)]
        leg_a, leg_b, hypotenuse = self.random.choice(triples)
        scale = 1.0 if difficulty <= 2 else self.random.choice([1.5, 2.0])
        leg_a *= scale
        leg_b *= scale
        hypotenuse *= scale
        a = Point("A", 0.0, 0.0)
        b = Point("B", min(6.0, leg_a), 0.0)
        c = Point("C", 0.0, min(5.0, leg_b))
        triangle = Triangle("ABC", a, b, c)
        return Scene(
            scene_id=scene_id,
            primitives=[triangle],
            relationships=[Relationship("perpendicular", ["AB", "AC"])],
            annotations={
                "template": "right_triangle_hypotenuse",
                "category": "length_distance",
                "difficulty": difficulty,
                "leg_a": leg_a,
                "leg_b": leg_b,
                "hypotenuse": hypotenuse,
                "side_labels": {"AB": f"{leg_a:g}", "AC": f"{leg_b:g}", "BC": "?"},
            },
        )

    def _parallel_transversal(self, scene_id: str, difficulty: int) -> Scene:
        angle = self.random.choice([45, 50, 55, 60, 65, 70])
        top_l = Line("l1", Point("P", -3.0, 2.0), Point("Q", 4.0, 2.0))
        bottom_l = Line("l2", Point("R", -3.0, -1.0), Point("S", 4.0, -1.0))
        transversal = Line("t", Point("T", -1.5, -2.0), Point("U", 2.0, 3.0))
        return Scene(
            scene_id=scene_id,
            primitives=[top_l, bottom_l, transversal],
            relationships=[Relationship("parallel", ["l1", "l2"])],
            annotations={
                "template": "parallel_transversal",
                "category": "spatial_relationships",
                "difficulty": difficulty,
                "given_angle": angle,
                "given_angle_label": "x",
                "target_angle_label": "y",
                "angle_labels": {"x": angle, "y": "?"},
            },
        )

    def _circle_area(self, scene_id: str, difficulty: int) -> Scene:
        radius = self.random.choice([2, 3, 4, 5, 6])
        circle = Circle("c", Point("O", 0.0, 0.0), float(radius))
        radius_line = Line("r", Point("O", 0.0, 0.0), Point("A", float(radius), 0.0), kind="dashed")
        return Scene(
            scene_id=scene_id,
            primitives=[circle, radius_line],
            annotations={
                "template": "circle_area",
                "category": "area_perimeter",
                "difficulty": difficulty,
                "radius": radius,
                "side_labels": {"OA": f"r={radius:g}"},
            },
        )

    def _polygon_area(self, scene_id: str, difficulty: int) -> Scene:
        base_a = self.random.choice([6, 8, 10])
        base_b = self.random.choice([3, 4, 5])
        height = self.random.choice([3, 4, 5])
        offset = (base_a - base_b) / 2.0
        a = Point("A", 0.0, 0.0)
        b = Point("B", float(base_a), 0.0)
        c = Point("C", offset + base_b, float(height))
        d = Point("D", offset, float(height))
        trapezoid = Polygon("ABCD", [a, b, c, d], fill="#e8f3ff")
        height_line = Line("h", Point("H1", d.x, d.y), Point("H2", d.x, 0.0), kind="dashed")
        return Scene(
            scene_id=scene_id,
            primitives=[trapezoid, height_line],
            relationships=[Relationship("parallel", ["AB", "CD"])],
            annotations={
                "template": "polygon_area",
                "category": "multi_step_reasoning",
                "difficulty": difficulty,
                "base_a": base_a,
                "base_b": base_b,
                "height": height,
                "side_labels": {"AB": f"{base_a:g}", "CD": f"{base_b:g}", "h": f"{height:g}"},
            },
        )
