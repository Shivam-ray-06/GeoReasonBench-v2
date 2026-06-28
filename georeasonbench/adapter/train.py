"""Training entry point placeholder for the GAA adapter."""

from __future__ import annotations

from georeasonbench.adapter.gaa_module import GeometryAwareAttentionAdapter


def main() -> None:
    adapter = GeometryAwareAttentionAdapter()
    print("GAA adapter prototype")
    print(f"Parameter count: {adapter.parameter_count():,}")
    print("Next step: connect these geometry tokens to a frozen VLM with LoRA fine-tuning.")


if __name__ == "__main__":
    main()
