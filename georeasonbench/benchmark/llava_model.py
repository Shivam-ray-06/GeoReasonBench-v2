"""Local LLaVA adapter placeholder.

This module documents the integration point while keeping the default project
light enough to run on machines without GPU dependencies.
"""

from __future__ import annotations

from typing import Any

from georeasonbench.benchmark.base_model import BaseVisionLanguageModel, ModelResponse


class LlavaModel(BaseVisionLanguageModel):
    name = "llava"

    def __init__(self, model_name: str = "llava-hf/llava-1.5-7b-hf"):
        self.model_name = model_name
        raise RuntimeError(
            "LLaVA support requires transformers, torch, a compatible vision processor, and GPU memory. "
            "Install the ML extras and replace this placeholder with the model-loading code for your hardware."
        )

    def predict(self, image_path: str | None, question: str, metadata: dict[str, Any] | None = None) -> ModelResponse:
        raise NotImplementedError
