from georeasonbench.generator.composer import SceneComposer
from georeasonbench.generator.solver import GeometrySolver


def test_triangle_missing_angle_solution():
    scene = SceneComposer(seed=1).compose("scene", difficulty=1, category="angle_computation")
    solution = GeometrySolver().solve(scene)
    known_sum = sum(scene.annotations["known_angles"].values())
    assert solution.numeric_answer == 180 - known_sum
    assert "triangle sum" in " ".join(solution.steps).lower()


def test_right_triangle_solution():
    scene = SceneComposer(seed=2).compose("scene", difficulty=1, category="length_distance")
    solution = GeometrySolver().solve(scene)
    assert solution.numeric_answer > 0
    assert "Pythagorean" in " ".join(solution.steps)
