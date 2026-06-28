"""OpenAI GPT-4o adapter skeleton.

Install the optional OpenAI SDK and set ``OPENAI_API_KEY`` before using this
adapter. It is separated from the core path so tests and generation do not
require network access or API keys.
"""

from __future__ import annotations

import base64
import os
import time
from pathlib import Path
from typing import Any

from georeasonbench.benchmark.base_model import BaseVisionLanguageModel, ModelResponse


class GPT4oModel(BaseVisionLanguageModel):
    name = "gpt-4o"

    def __init__(self, model: str = "gpt-4o"):
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError("Install the optional OpenAI SDK: pip install openai") from exc
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY is required for GPT-4o benchmarking")
        self.client = OpenAI()
        self.model = model

    def predict(self, image_path: str | None, question: str, metadata: dict[str, Any] | None = None) -> ModelResponse:
        if image_path is None:
            raise ValueError("GPT-4o benchmarking requires a diagram image path")
        started = time.perf_counter()
        image_bytes = Path(image_path).read_bytes()
        encoded = base64.b64encode(image_bytes).decode("ascii")
        response = self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": f"Solve the geometry problem. Return the final answer first, then concise reasoning.\n\n{question}"},
                        {"type": "input_image", "image_url": f"data:image/svg+xml;base64,{encoded}"},
                    ],
                }
            ],
        )
        text = response.output_text
        first_line = text.strip().splitlines()[0] if text.strip() else ""
        return ModelResponse(answer=first_line, reasoning_trace=text, latency_ms=(time.perf_counter() - started) * 1000.0, raw={"id": response.id})
