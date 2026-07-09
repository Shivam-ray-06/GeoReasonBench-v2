"""Local LLaVA adapter.

This module uses transformers to load and run LLaVA locally.
Requires transformers, torch, and Pillow.
"""

from __future__ import annotations

import time
from typing import Any
from PIL import Image

from georeasonbench.benchmark.base_model import BaseVisionLanguageModel, ModelResponse


class LlavaModel(BaseVisionLanguageModel):
    name = "llava"

    def __init__(self, model_name: str = "llava-hf/llava-1.5-7b-hf"):
        try:
            import torch
            from transformers import AutoProcessor, LlavaForConditionalGeneration
        except ImportError as exc:
            raise RuntimeError("LLaVA support requires transformers and torch. Please install them.") from exc

        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        if torch.backends.mps.is_available():
            self.device = "mps"
        
        self.processor = AutoProcessor.from_pretrained(model_name)
        self.model = LlavaForConditionalGeneration.from_pretrained(
            model_name, 
            torch_dtype=torch.float16 if self.device != "cpu" else torch.float32, 
            low_cpu_mem_usage=True
        ).to(self.device)

    def predict(self, image_path: str | None, question: str, metadata: dict[str, Any] | None = None) -> ModelResponse:
        if image_path is None:
            raise ValueError("LLaVA benchmarking requires a diagram image path")
        
        started = time.perf_counter()
        
        prompt = f"USER: <image>\nSolve the geometry problem. Return the final answer first, then concise reasoning.\n\n{question}\nASSISTANT:"
        image = Image.open(image_path).convert("RGB")
        
        inputs = self.processor(text=prompt, images=image, return_tensors="pt").to(self.device)
        
        import torch
        if self.device != "cpu":
            inputs = {k: v.to(torch.float16) if v.dtype == torch.float32 else v for k, v in inputs.items()}
            
        generate_ids = self.model.generate(**inputs, max_new_tokens=256)
        output_text = self.processor.batch_decode(generate_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
        
        response_text = output_text.split("ASSISTANT:")[-1].strip()
        first_line = response_text.splitlines()[0] if response_text.strip() else ""
        
        return ModelResponse(
            answer=first_line, 
            reasoning_trace=response_text, 
            latency_ms=(time.perf_counter() - started) * 1000.0
        )
