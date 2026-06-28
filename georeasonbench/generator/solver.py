"""Symbolic and numeric solver for generated geometry scenes."""

from __future__ import annotations

import math

from georeasonbench.generator.schema import Scene, SolutionTrace


class GeometrySolver:
    """Solves templates emitted by ``SceneComposer``.

    The solver is intentionally explicit. Every answer includes a trace that can
    be used later to evaluate whether an MLLM reached the answer for the right
    reason, not only whether it guessed the final number.
    """

    def solve(self, scene: Scene) -> SolutionTrace:
        template = scene.annotations.get("template")
        if template == "triangle_missing_angle":
            return self._triangle_missing_angle(scene)
        if template == "right_triangle_hypotenuse":
            return self._right_triangle_hypotenuse(scene)
        if template == "parallel_transversal":
            return self._parallel_transversal(scene)
        if template == "circle_area":
            return self._circle_area(scene)
        if template == "polygon_area":
            return self._polygon_area(scene)
        raise ValueError(f"Unsupported scene template: {template!r}")

    def _triangle_missing_angle(self, scene: Scene) -> SolutionTrace:
        known = scene.annotations["known_angles"]
        target = scene.annotations["target_angle"]
        missing = 180.0 - sum(float(value) for value in known.values())
        known_text = " + ".join(f"{label}={value:g}" for label, value in known.items())
        return SolutionTrace(
            answer=f"{missing:.1f} degrees",
            numeric_answer=round(missing, 4),
            steps=[
                "The interior angles of a triangle sum to 180 degrees.",
                f"The known angles are {known_text}.",
                f"{target} = 180 - {sum(float(value) for value in known.values()):.1f} = {missing:.1f} degrees.",
            ],
        )

    def _right_triangle_hypotenuse(self, scene: Scene) -> SolutionTrace:
        leg_a = float(scene.annotations["leg_a"])
        leg_b = float(scene.annotations["leg_b"])
        hypotenuse = math.sqrt(leg_a * leg_a + leg_b * leg_b)
        return SolutionTrace(
            answer=f"{hypotenuse:.2f}",
            numeric_answer=round(hypotenuse, 4),
            steps=[
                "The marked triangle is right angled.",
                "Apply the Pythagorean theorem: c^2 = a^2 + b^2.",
                f"c = sqrt({leg_a:g}^2 + {leg_b:g}^2) = {hypotenuse:.2f}.",
            ],
        )

    def _parallel_transversal(self, scene: Scene) -> SolutionTrace:
        angle = float(scene.annotations["given_angle"])
        target = scene.annotations["target_angle_label"]
        return SolutionTrace(
            answer=f"{angle:.1f} degrees",
            numeric_answer=round(angle, 4),
            steps=[
                "The two horizontal lines are marked parallel.",
                "Corresponding angles made by a transversal across parallel lines are equal.",
                f"Therefore {target} = {angle:.1f} degrees.",
            ],
        )

    def _circle_area(self, scene: Scene) -> SolutionTrace:
        radius = float(scene.annotations["radius"])
        area = math.pi * radius * radius
        return SolutionTrace(
            answer=f"{area:.2f}",
            numeric_answer=round(area, 4),
            steps=[
                "The area of a circle is pi times radius squared.",
                f"Here r = {radius:g}.",
                f"Area = pi * {radius:g}^2 = {area:.2f}.",
            ],
        )

    def _polygon_area(self, scene: Scene) -> SolutionTrace:
        base_a = float(scene.annotations["base_a"])
        base_b = float(scene.annotations["base_b"])
        height = float(scene.annotations["height"])
        area = (base_a + base_b) * height / 2.0
        return SolutionTrace(
            answer=f"{area:.2f}",
            numeric_answer=round(area, 4),
            steps=[
                "The shaded quadrilateral is a trapezoid.",
                "Use area = (base1 + base2) * height / 2.",
                f"Area = ({base_a:g} + {base_b:g}) * {height:g} / 2 = {area:.2f}.",
            ],
        )
