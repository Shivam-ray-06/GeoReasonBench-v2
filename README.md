# GeoReasonBench

GeoReasonBench is a Python and C++ research-engineering project for evaluating geometric reasoning in multimodal language models. It generates synthetic geometry diagrams with symbolic ground truth, runs model benchmarks, classifies failure modes, and includes a lightweight Geometry-Aware Attention adapter prototype.

The project is designed as an internship portfolio piece: it shows dataset engineering, geometric algorithms, benchmark design, C++ acceleration, ML systems thinking, and clear experiment reporting.

## Why It Is Interview-Relevant

- **Apple angle:** geometry and spatial reasoning connect naturally to on-device multimodal intelligence, Core ML deployment, and correctness-focused ML systems.
- **Google angle:** benchmark generation, model evaluation, scalable tooling, and failure taxonomy align with research and applied ML engineering roles.
- **Systems signal:** the geometric kernels live in C++ and are exposed to Python through an optional pybind11 extension.
- **Research signal:** every generated problem includes a diagram, structured metadata, symbolic answer, and step-by-step reasoning trace.

## Project Layout

```text
GeoReasonBench/
├── georeasonbench/
│   ├── generator/        # primitives, composer, solver, renderer, dataset pipeline
│   ├── benchmark/        # model interface, evaluator, batch runner, MLLM adapters
│   ├── analysis/         # failure taxonomy, summaries, Markdown reports
│   └── adapter/          # Geometry-Aware Attention prototype
├── geometry_core_cpp/    # optional C++ geometry kernel via pybind11
├── scripts/              # dataset generation, benchmarking, analysis CLIs
├── demo/                 # Gradio-compatible demo with CLI fallback
├── tests/                # unit tests for core behavior
├── configs/              # experiment configuration templates
└── paper/                # starter research-report materials
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/generate_dataset.py --n 25 --output-dir data/generated
python scripts/run_benchmark.py --dataset data/generated --model oracle --output results/oracle.json
python scripts/analyze_results.py --results results/oracle.json --output reports/oracle_report.md
pytest
```

The core generator only needs Python and numpy. SVG rendering uses the standard library, so the dataset can be generated before installing heavy plotting or ML packages.

## Optional C++ Acceleration

```bash
pip install -e ".[cpp]"
cd geometry_core_cpp
pip install -e .
cd ..
python -c "from georeasonbench import cpp_bridge; print(cpp_bridge.using_cpp())"
```

When the extension is built, distance, angle, line-intersection, and polygon-area kernels dispatch to C++ automatically. Without it, the Python fallback is used.

## Generate A Dataset

```bash
python scripts/generate_dataset.py --n 100 --difficulty mixed --categories all --output-dir data/generated
```

Outputs:

- `dataset.jsonl`: one problem per line
- `metadata.json`: dataset card
- `splits.json`: train/val/test IDs
- `diagrams/*.svg`: rendered diagrams

## Run A Benchmark

```bash
python scripts/run_benchmark.py --dataset data/generated --model text_baseline --output results/text_baseline.json
```

Available built-in models:

- `oracle`: returns symbolic ground truth, useful for validating the pipeline
- `text_baseline`: weak prompt-only baseline

Optional adapter skeletons are included for GPT-4o, Gemini, and LLaVA. They are intentionally isolated so local tests do not require API keys, network access, or GPU memory.

## Geometry-Aware Attention Adapter

`georeasonbench/adapter/gaa_module.py` implements a dependency-light prototype of the proposed Geometry-Aware Attention idea. It turns primitive-level features into VLM-compatible tokens. This is not a full trained adapter yet; it is a clean architecture stub ready for a PyTorch implementation.

```bash
python scripts/train_adapter.py
```

## Test

```bash
pytest -q
```

The tests cover primitive math, solver traces, dataset writing, SVG creation, and evaluator metrics.

## Next Research Milestones

1. Add more composition rules: cyclic quadrilaterals, tangents, congruent triangles, auxiliary-line tasks.
2. Run GPT-4o/Gemini/LLaVA on the generated test split.
3. Build a manually reviewed hard subset for stronger credibility.
4. Replace the numpy GAA prototype with a PyTorch module and LoRA training loop.
5. Export the trained adapter through Core ML for an Apple-specific demo.

## License

MIT.
