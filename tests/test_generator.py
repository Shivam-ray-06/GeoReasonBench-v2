from pathlib import Path

from georeasonbench import DatasetGenerator, load_dataset


def test_dataset_generation_writes_jsonl_and_svgs(tmp_path: Path):
    output = tmp_path / "generated"
    problems = DatasetGenerator(seed=3).generate(n=5, output_dir=output)
    assert len(problems) == 5
    assert (output / "dataset.jsonl").exists()
    assert (output / "metadata.json").exists()
    assert len(load_dataset(output)) == 5
    assert any((output / problem.diagram_path).exists() for problem in problems if problem.diagram_path)
