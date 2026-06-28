"""Core ML export placeholder for the Geometry-Aware Attention adapter."""

from __future__ import annotations

from pathlib import Path


def export_placeholder(output_path: str | Path = "artifacts/gaa_adapter_coreml_notes.md") -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "# Core ML Export Plan\n\n"
        "1. Re-implement the numpy prototype as a small PyTorch module.\n"
        "2. Trace or script the module with representative geometry-token inputs.\n"
        "3. Convert with coremltools and validate outputs on Apple silicon.\n",
        encoding="utf-8",
    )
    return output


if __name__ == "__main__":
    path = export_placeholder()
    print(f"Wrote {path}")
