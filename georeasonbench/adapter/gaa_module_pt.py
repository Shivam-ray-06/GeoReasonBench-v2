"""PyTorch implementation of the Geometry-Aware Attention adapter.

This module replicates the functionality of the NumPy prototype using PyTorch
and adds LoRA support for parameter-efficient fine-tuning.
"""

from __future__ import annotations

from dataclasses import dataclass

try:
    import torch
    import torch.nn as nn
except ImportError as exc:
    raise RuntimeError("PyTorch is required for this module. Please install it.") from exc

from georeasonbench.adapter.gaa_module import GeometryAwareAttentionConfig


class GeometryAwareAttentionAdapterPT(nn.Module):
    def __init__(self, config: GeometryAwareAttentionConfig | None = None, seed: int = 13):
        super().__init__()
        self.config = config or GeometryAwareAttentionConfig()
        
        torch.manual_seed(seed)
        
        self.primitive_projection = nn.Linear(6, self.config.geometry_token_dim, bias=False)
        self.relation_projection = nn.Linear(4, self.config.relation_dim, bias=False)
        self.output_projection = nn.Linear(
            self.config.geometry_token_dim + self.config.relation_dim, 
            self.config.visual_dim,
            bias=False
        )

        # Initialize weights matching the numpy version (normal 0, 0.02)
        nn.init.normal_(self.primitive_projection.weight, mean=0.0, std=0.02)
        nn.init.normal_(self.relation_projection.weight, mean=0.0, std=0.02)
        nn.init.normal_(self.output_projection.weight, mean=0.0, std=0.02)

    def forward(self, primitive_features: torch.Tensor) -> torch.Tensor:
        """Project geometric primitive features into VLM-compatible tokens.

        ``primitive_features`` shape: [batch_size, num_primitives, 6] or [num_primitives, 6].
        Columns: x_center, y_center, width, height, angle, confidence.
        """
        if primitive_features.ndim == 2:
            primitive_features = primitive_features.unsqueeze(0)
            
        if primitive_features.shape[-1] != 6:
            raise ValueError("primitive_features must have shape [..., 6]")
            
        # Clip to max primitives
        clipped = primitive_features[:, :self.config.max_primitives, :]
        batch_size, num_prims, _ = clipped.shape
        
        primitive_tokens = self.primitive_projection(clipped)
        
        # Calculate pairwise relations
        relation_tokens = []
        for b in range(batch_size):
            rel = self._pairwise_relation_summary(clipped[b])
            relation_tokens.append(rel)
        relation_summary = torch.stack(relation_tokens) # [batch, 4]
        
        relation_proj = self.relation_projection(relation_summary) # [batch, relation_dim]
        # Repeat for each primitive
        relation_proj = relation_proj.unsqueeze(1).expand(-1, num_prims, -1)
        
        merged = torch.cat([primitive_tokens, relation_proj], dim=-1)
        output = self.output_projection(merged)
        return output

    def _pairwise_relation_summary(self, primitive_features: torch.Tensor) -> torch.Tensor:
        num_features = primitive_features.size(0)
        if num_features < 2:
            return torch.zeros(4, dtype=primitive_features.dtype, device=primitive_features.device)
            
        centers = primitive_features[:, :2]
        deltas = centers.unsqueeze(1) - centers.unsqueeze(0)
        distances = torch.sqrt(torch.sum(deltas * deltas, dim=-1))
        
        # Get upper triangular elements
        upper_indices = torch.triu_indices(num_features, num_features, offset=1)
        upper = distances[upper_indices[0], upper_indices[1]]
        
        angles = primitive_features[:, 4]
        angle_diffs = torch.abs(angles.unsqueeze(1) - angles.unsqueeze(0))
        angle_upper = angle_diffs[upper_indices[0], upper_indices[1]]
        
        return torch.stack([
            torch.mean(upper),
            torch.std(upper, unbiased=False) if upper.numel() > 1 else torch.zeros_like(upper[0]),
            torch.mean(angle_upper),
            torch.std(angle_upper, unbiased=False) if angle_upper.numel() > 1 else torch.zeros_like(angle_upper[0]),
        ])

def add_lora_to_gaa(module: GeometryAwareAttentionAdapterPT, r: int = 8, lora_alpha: int = 16):
    """Wrap the linear layers with LoRA using peft."""
    try:
        from peft import get_peft_model, LoraConfig
    except ImportError as exc:
        raise RuntimeError("peft is required for LoRA support. Please install it.") from exc

    config = LoraConfig(
        r=r,
        lora_alpha=lora_alpha,
        target_modules=["primitive_projection", "relation_projection", "output_projection"],
        lora_dropout=0.1,
        bias="none",
    )
    return get_peft_model(module, config)
