"""Small end-to-end GeoReasonBench demo."""

from __future__ import annotations

from georeasonbench import DatasetGenerator
from georeasonbench.benchmark.runner import BenchmarkRunner, load_model


def main() -> None:
    output_dir = "data/demo"
    generator = DatasetGenerator(seed=11)
    problems = generator.generate(n=5, output_dir=output_dir)
    runner = BenchmarkRunner(load_model("oracle"))
    result = runner.run([problem.to_dict() for problem in problems], output_path="results/demo_oracle.json")

    print("GeoReasonBench demo")
    print(f"Generated {len(problems)} problems in {output_dir}")
    print(f"Oracle accuracy: {result['metrics']['accuracy']:.3f}")
    print("Sample question:")
    print(problems[0].question)
    print(f"Answer: {problems[0].answer}")


if __name__ == "__main__":
    main()
