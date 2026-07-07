"""Interactive demo entry point.

If Gradio is installed, this launches a small UI. Otherwise it prints a CLI
preview so the demo remains usable in minimal environments.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from georeasonbench import DatasetGenerator


def generate_preview(seed: int = 7) -> tuple[str, str]:
    problem = DatasetGenerator(seed=seed).generate(n=1, output_dir="data/dempipo", render=True)[0]
    trace = "\n".join(problem.solution.steps)
    return problem.question, f"Answer: {problem.answer}\n\n{trace}"


def launch() -> None:
    try:
         import gradio as gr
    except ImportError:
        question, answer = generate_preview()
        print(question)
        print()
        print(answer)
        print("\nInstall gradio to launch the browser UI: pip install gradio")
        return

    with gr.Blocks(title="GeoReasonBench") as demo:
        gr.Markdown("# GeoReasonBench")
        seed = gr.Number(value=7, precision=0, label="Seed")
        question = gr.Textbox(label="Generated problem")
        answer = gr.Textbox(label="Symbolic ground truth")
        button = gr.Button("Generate")
        button.click(generate_preview, inputs=seed, outputs=[question, answer])
    demo.launch()


if __name__ == "__main__":
    launch()