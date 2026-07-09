"""Export PyTorch GAA module to Apple Core ML."""

from __future__ import annotations

import argparse
from pathlib import Path

try:
    import torch
    import coremltools as ct
except ImportError as exc:
    raise RuntimeError("PyTorch and coremltools are required. Install with pip install torch coremltools") from exc

from georeasonbench.adapter.gaa_module_pt import GeometryAwareAttentionAdapterPT


def export_to_coreml(output_path: str | Path = "artifacts/gaa_adapter.mlpackage") -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    
    # 1. Initialize PyTorch model
    model = GeometryAwareAttentionAdapterPT()
    model.eval()
    
    # 2. Create sample input and trace
    # Max primitives is 32 by default, feature dim is 6
    sample_input = torch.rand((1, 32, 6))
    traced_model = torch.jit.trace(model, sample_input)
    
    # 3. Convert to Core ML
    # We specify inputs for coremltools
    input_tensor = ct.TensorType(name="primitive_features", shape=(1, 32, 6))
    
    mlmodel = ct.convert(
        traced_model,
        inputs=[input_tensor],
        convert_to="mlprogram",
        compute_precision=ct.precision.FLOAT16,
    )
    
    # Save the model
    mlmodel.save(str(output))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export GAA to CoreML")
    parser.add_argument("--output", type=str, default="artifacts/gaa_adapter.mlpackage", help="Output path")
    args = parser.parse_args()
    
    out_path = export_to_coreml(args.output)
    print(f"Successfully exported Core ML model to {out_path}")
