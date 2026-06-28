from georeasonbench.benchmark.base_model import ModelResponse
from georeasonbench.benchmark.evaluator import Evaluator


def test_numeric_tolerance_scoring():
    problem = {
        "problem_id": "p1",
        "answer": "60.0 degrees",
        "answer_type": "numeric",
        "solution": {"numeric_answer": 60.0},
        "category": "angle_computation",
        "difficulty": 1,
    }
    row = Evaluator().score_response(problem, ModelResponse(answer="60.01 degrees"))
    assert row["correct"]


def test_evaluate_group_metrics():
    problems = [
        {"problem_id": "p1", "answer": "5", "answer_type": "numeric", "solution": {"numeric_answer": 5}, "category": "length", "difficulty": 1},
        {"problem_id": "p2", "answer": "7", "answer_type": "numeric", "solution": {"numeric_answer": 7}, "category": "length", "difficulty": 2},
    ]
    responses = [ModelResponse(answer="5"), ModelResponse(answer="10")]
    metrics = Evaluator().evaluate(problems, responses)
    assert metrics["accuracy"] == 0.5
    assert metrics["by_category"]["length"] == 0.5
