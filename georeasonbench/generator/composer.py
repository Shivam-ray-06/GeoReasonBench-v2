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
            CompositionRule("cyclic_quadrilateral", "advanced_rules", 4, self._cyclic_quadrilateral),
            CompositionRule("tangent_length", "advanced_rules", 4, self._tangent_length),
            CompositionRule("congruent_triangles", "advanced_rules", 3, self._congruent_triangles),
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

    def _cyclic_quadrilateral(self, scene_id: str, difficulty: int) -> Scene:
        angle_a = self.random.choice([60, 70, 80, 90, 100, 110, 120])
        circle = Circle("c", Point("O", 0.0, 0.0), 3.0)
        a = Point("A", 3.0 * math.cos(math.radians(200)), 3.0 * math.sin(math.radians(200)))
        b = Point("B", 3.0 * math.cos(math.radians(340)), 3.0 * math.sin(math.radians(340)))
        c = Point("C", 3.0 * math.cos(math.radians(40)), 3.0 * math.sin(math.radians(40)))
        d = Point("D", 3.0 * math.cos(math.radians(130)), 3.0 * math.sin(math.radians(130)))
        quad = Polygon("ABCD", [a, b, c, d])

        return Scene(
            scene_id=scene_id,
            primitives=[circle, quad],
            relationships=[Relationship("cyclic", ["c", "ABCD"])],
            annotations={
                "template": "cyclic_quadrilateral",
                "category": "advanced_rules",
                "difficulty": difficulty,
                "known_angle": angle_a,
                "known_angle_label": "A",
                "target_angle_label": "C",
                "angle_labels": {"A": angle_a, "C": "?"},
            }
        )

    def _tangent_length(self, scene_id: str, difficulty: int) -> Scene:
        radius = self.random.choice([3, 5, 8])
        pt_length = self.random.choice([4, 12, 15])
        op_length = math.sqrt(radius**2 + pt_length**2)
        
        o = Point("O", 0.0, 0.0)
        t = Point("T", float(radius), 0.0)
        p = Point("P", float(radius), float(pt_length))
        
        circle = Circle("c", o, float(radius))
        tangent_segment = Line("PT", p, t)
        radius_segment = Line("OT", o, t, kind="dashed")
        op_segment = Line("OP", o, p, kind="dashed")
        
        return Scene(
            scene_id=scene_id,
            primitives=[circle, tangent_segment, radius_segment, op_segment],
            relationships=[Relationship("tangent", ["PT", "c"])],
            annotations={
                "template": "tangent_length",
                "category": "advanced_rules",
                "difficulty": difficulty,
                "radius": radius,
                "pt_length": pt_length,
                "op_length": op_length,
                "side_labels": {"OT": f"{radius:g}", "PT": f"{pt_length:g}", "OP": "?"},
            }
        )

    def _congruent_triangles(self, scene_id: str, difficulty: int) -> Scene:
        side1 = self.random.choice([4.0, 5.0, 6.0])
        side2 = self.random.choice([3.0, 4.0, 7.0])
        angle = self.random.choice([40, 50, 60])
        
        a1 = Point("A", 0.0, 0.0)
        b1 = Point("B", side1, 0.0)
        c1 = Point("C", side2 * math.cos(math.radians(angle)), side2 * math.sin(math.radians(angle)))
        t1 = Triangle("ABC", a1, b1, c1)
        
        a2 = Point("D", 8.0, 0.0)
        b2 = Point("E", 8.0 + side1, 0.0)
        c2 = Point("F", 8.0 + side2 * math.cos(math.radians(angle)), side2 * math.sin(math.radians(angle)))
        t2 = Triangle("DEF", a2, b2, c2)
        
        return Scene(
            scene_id=scene_id,
            primitives=[t1, t2],
            relationships=[Relationship("congruent", ["ABC", "DEF"])],
            annotations={
                "template": "congruent_triangles",
                "category": "advanced_rules",
                "difficulty": difficulty,
                "side_AB": side1,
                "side_DE": side1,
                "side_labels": {"AB": f"{side1:g}", "AC": f"{side2:g}", "DE": "?", "DF": f"{side2:g}"},
                "target_side_label": "DE"
            }
        )
