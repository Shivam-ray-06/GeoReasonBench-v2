"""Question generation for composed scenes."""

from __future__ import annotations

from georeasonbench.generator.schema import GeneratedProblem, Scene
from georeasonbench.generator.solver import GeometrySolver


class QuestionGenerator:
    def __init__(self, solver: GeometrySolver | None = None):
        self.solver = solver or GeometrySolver()

    def build(self, problem_id: str, scene: Scene) -> GeneratedProblem:
        template = scene.annotations["template"]
        solution = self.solver.solve(scene)
        question, answer_type = self._question_for_template(scene, template)
        return GeneratedProblem(
            problem_id=problem_id,
            difficulty=int(scene.annotations.get("difficulty", 1)),
            category=str(scene.annotations.get("category", template)),
            question=question,
            answer=solution.answer,
            answer_type=answer_type,
            solution=solution,
            scene=scene,
            metadata={
                "template": template,
                "cpp_accelerated": False,
                "expected_reasoning_steps": len(solution.steps),
            },
        )

    def _question_for_template(self, scene: Scene, template: str) -> tuple[str, str]:
        if template == "triangle_missing_angle":
            known = scene.annotations["known_angles"]
            return (
                f"In triangle ABC, angle A is {known['A']:g} degrees and angle B is {known['B']:g} degrees. "
                "What is the measure of angle C?",
                "numeric",
            )
        if template == "right_triangle_hypotenuse":
            return (
                f"Triangle ABC is right angled at A. AB = {scene.annotations['leg_a']:g} and "
                f"AC = {scene.annotations['leg_b']:g}. What is BC?",
                "numeric",
            )
        if template == "parallel_transversal":
            return (
                f"Lines l1 and l2 are parallel. A transversal creates angle x = {scene.annotations['given_angle']:g} degrees. "
                "What is the corresponding angle y?",
                "numeric",
            )
        if template == "circle_area":
            return (
                f"Circle c has radius {scene.annotations['radius']:g}. What is its area? Round to two decimals.",
                "numeric",
            )
        if template == "polygon_area":
            return (
                f"The shaded trapezoid has bases {scene.annotations['base_a']:g} and {scene.annotations['base_b']:g}, "
                f"with height {scene.annotations['height']:g}. What is its area?",
                "numeric",
            )
        raise ValueError(f"Unsupported template: {template!r}")
