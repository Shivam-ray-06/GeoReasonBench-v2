# 📐 GeoReasonBench

GeoReasonBench is a comprehensive Python and C++ research-engineering project for evaluating geometric reasoning in multimodal language models. It generates synthetic geometry diagrams with symbolic ground truth, runs model benchmarks, classifies failure modes, and includes a lightweight Geometry-Aware Attention adapter prototype.

---

## 📑 Table of Contents
1. [🌟 Key Features](#-key-features)
2. [📁 Project Architecture](#-project-architecture)
3. [🚀 Quick Start (Installation)](#-quick-start-installation)
4. [⚡ Optional C++ Acceleration](#-optional-c-acceleration)
5. [📊 Generating Datasets](#-generating-datasets)
6. [📈 Running Benchmarks](#-running-benchmarks)
7. [🧠 Geometry-Aware Attention Adapter](#-geometry-aware-attention-adapter)
8. [🧪 Testing & CI](#-testing--ci)
9. [🔮 Future Roadmap](#-future-roadmap)
10. [📜 License](#-license)

---

## 🌟 Key Features
- **Benchmark Generation:** End-to-end dataset engineering and scalable tooling.
- **Multimodal Evaluation:** Evaluate LLMs and VLMs on spatial and geometry reasoning tasks.
- **Geometry-Aware Attention:** Prototype adapter for injecting primitive-level features into VLMs.
- **C++ Kernels:** Optional C++ PyBind11 extensions for heavy geometric computations.
- **Structured Traceability:** Every problem includes a diagram, metadata, answer, and a symbolic reasoning trace.

---

## 📁 Project Architecture

The repository is modularized into distinct components:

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

---

## 🚀 Quick Start (Installation)

Getting started is easy. You can run the basic generator with just Python and NumPy.

```bash
# 1. Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install the package in editable mode
pip install -e ".[dev]"

# 3. Generate a sample dataset
python scripts/generate_dataset.py --n 25 --output-dir data/generated

# 4. Run the benchmark (using oracle)
python scripts/run_benchmark.py --dataset data/generated --model oracle --output results/oracle.json

# 5. Analyze results
python scripts/analyze_results.py --results results/oracle.json --output reports/oracle_report.md
```

---

## ⚡ Optional C++ Acceleration

For massive datasets, geometric computations (distance, angle, polygon area) can be offloaded to C++.

```bash
# Install with C++ dependencies
pip install -e ".[cpp]"
cd geometry_core_cpp
pip install -e .
cd ..

# Verify it works
python -c "from georeasonbench import cpp_bridge; print(cpp_bridge.using_cpp())"
```

---

## 📊 Generating Datasets

Create synthetic geometry problems of varying difficulties.

```bash
python scripts/generate_dataset.py --n 100 --difficulty mixed --categories all --output-dir data/generated
```
**Outputs Generated:**
- `dataset.jsonl`: Contains one problem per line.
- `metadata.json`: Dataset configuration card.
- `splits.json`: Train/Validation/Test split IDs.
- `diagrams/*.svg`: Rendered vector diagrams for models.

---

## 📈 Running Benchmarks

Evaluate baseline text models or powerful VLMs on your dataset.

```bash
python scripts/run_benchmark.py --dataset data/generated --model text_baseline --output results/text_baseline.json
```
**Supported Built-in Models:**
- `oracle`: Ideal for pipeline validation, returning symbolic ground truths.
- `text_baseline`: A weak prompt-only model.
*(Adapter skeletons for GPT-4o, Gemini, and LLaVA are included and isolated from local tests.)*

---

## 🧠 Geometry-Aware Attention Adapter

The `georeasonbench/adapter/gaa_module.py` module contains a clean prototype architecture of the Geometry-Aware Attention mechanism. This transforms primitive features into tokens for VLMs.

```bash
# Run the adapter training script stub
python scripts/train_adapter.py
```

---

## 🧪 Testing & CI

Ensure the core pipeline is completely functional:

```bash
pytest -q
```
*Coverage includes math primitives, dataset creation, SVG rendering, and solver logic.*

---

## 🔮 Future Roadmap
1. **Advanced Rules:** Add cyclic quadrilaterals, tangents, and congruent triangles.
2. **VLM Integration:** Run end-to-end evaluations on GPT-4o, Gemini, and LLaVA.
3. **Hard Subset:** Construct a manually verified subset for robust benchmarking.
4. **PyTorch GAA:** Migrate the numpy GAA prototype to a fully trainable PyTorch module using LoRA.
5. **Apple Core ML:** Export the trained adapter for native on-device demonstrations.

---

## 📜 License
This project is licensed under the MIT License.
