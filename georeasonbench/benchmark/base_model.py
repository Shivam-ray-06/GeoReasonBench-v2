"""Model interface used by the benchmark runner."""

from __future__ import annotations

import abc
import time
from dataclasses import dataclass
from typing import Any


@dataclass
class ModelResponse:
    answer: str
    reasoning_trace: str = ""
    confidence: float | None = None
    latency_ms: float | None = None
    token_count: int | None = None
    raw: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "answer": self.answer,
            "reasoning_trace": self.reasoning_trace,
            "confidence": self.confidence,
            "latency_ms": self.latency_ms,
            "token_count": self.token_count,
            "raw": self.raw,
        }


class BaseVisionLanguageModel(abc.ABC):
    name = "base"

    @abc.abstractmethod
    def predict(self, image_path: str | None, question: str, metadata: dict[str, Any] | None = None) -> ModelResponse:
        raise NotImplementedError


class SymbolicOracleModel(BaseVisionLanguageModel):
    """Benchmark sanity-check model that returns symbolic ground truth."""

    name = "symbolic_oracle"

    def predict(self, image_path: str | None, question: str, metadata: dict[str, Any] | None = None) -> ModelResponse:
        started = time.perf_counter()
        metadata = metadata or {}
        solution = metadata.get("solution", {})
        steps = solution.get("steps", [])
        answer = str(metadata.get("answer", solution.get("answer", "")))
        latency_ms = (time.perf_counter() - started) * 1000.0
        return ModelResponse(
            answer=answer,
            reasoning_trace="\n".join(str(step) for step in steps),
            confidence=1.0,
            latency_ms=latency_ms,
            token_count=len(question.split()) + len(answer.split()),
            raw={"source": "ground_truth"},
        )


class NumericTextBaseline(BaseVisionLanguageModel):
    """A deliberately weak baseline that returns the first number in the prompt."""

    name = "numeric_text_baseline"

    def predict(self, image_path: str | None, question: str, metadata: dict[str, Any] | None = None) -> ModelResponse:
        import re

        started = time.perf_counter()
        match = re.search(r"-?\d+(?:\.\d+)?", question)
        answer = match.group(0) if match else "unknown"
        return ModelResponse(
            answer=answer,
            reasoning_trace="Extracted a number from the text prompt without reading the diagram.",
            confidence=0.15,
            latency_ms=(time.perf_counter() - started) * 1000.0,
            raw={"source": "text_baseline"},
        )
