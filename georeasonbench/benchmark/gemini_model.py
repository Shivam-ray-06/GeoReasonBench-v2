"""Gemini vision adapter skeleton."""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from georeasonbench.benchmark.base_model import BaseVisionLanguageModel, ModelResponse


class GeminiModel(BaseVisionLanguageModel):
    name = "gemini"

    def __init__(self, model: str = "gemini-1.5-pro"):
        try:
            import google.generativeai as genai
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError("Install the optional Gemini SDK: pip install google-generativeai") from exc
        if not os.getenv("GOOGLE_API_KEY"):
            raise RuntimeError("GOOGLE_API_KEY is required for Gemini benchmarking")
        genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
        self.model = genai.GenerativeModel(model)

    def predict(self, image_path: str | None, question: str, metadata: dict[str, Any] | None = None) -> ModelResponse:
        if image_path is None:
            raise ValueError("Gemini benchmarking requires a diagram image path")
        started = time.perf_counter()
        image = Path(image_path).read_text(encoding="utf-8")
        response = self.model.generate_content([question, image])
        text = response.text or ""
        first_line = text.strip().splitlines()[0] if text.strip() else ""
        return ModelResponse(answer=first_line, reasoning_trace=text, latency_ms=(time.perf_counter() - started) * 1000.0)
