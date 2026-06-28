"""Lightweight Geometry-Aware Attention adapter prototype.

This module is intentionally dependency-light. It captures the proposed adapter
shape using numpy so the design is inspectable without a GPU. A production
variant would replace the numpy projections with PyTorch modules and connect
the output tokens to a VLM cross-attention layer.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class GeometryAwareAttentionConfig:
    visual_dim: int = 768
    geometry_token_dim: int = 128
    max_primitives: int = 32
    relation_dim: int = 32


class GeometryAwareAttentionAdapter:
    def __init__(self, config: GeometryAwareAttentionConfig | None = None, seed: int = 13):
        self.config = config or GeometryAwareAttentionConfig()
        rng = np.random.default_rng(seed)
        self.primitive_projection = rng.normal(
            0.0,
            0.02,
            size=(6, self.config.geometry_token_dim),
        )
        self.relation_projection = rng.normal(
            0.0,
            0.02,
            size=(4, self.config.relation_dim),
        )
        self.output_projection = rng.normal(
            0.0,
            0.02,
            size=(self.config.geometry_token_dim + self.config.relation_dim, self.config.visual_dim),
        )

    def parameter_count(self) -> int:
        return int(self.primitive_projection.size + self.relation_projection.size + self.output_projection.size)

    def encode(self, primitive_features: np.ndarray) -> np.ndarray:
        """Project geometric primitive features into VLM-compatible tokens.

        ``primitive_features`` columns are expected to be:
        x_center, y_center, width, height, angle, confidence.
        """

        if primitive_features.ndim != 2 or primitive_features.shape[1] != 6:
            raise ValueError("primitive_features must have shape [num_primitives, 6]")
        clipped = primitive_features[: self.config.max_primitives]
        primitive_tokens = clipped @ self.primitive_projection
        relation_tokens = self._pairwise_relation_summary(clipped)
        relation_tokens = relation_tokens @ self.relation_projection
        relation_tokens = np.repeat(relation_tokens[None, :], primitive_tokens.shape[0], axis=0)
        merged = np.concatenate([primitive_tokens, relation_tokens], axis=1)
        return merged @ self.output_projection

    def _pairwise_relation_summary(self, primitive_features: np.ndarray) -> np.ndarray:
        if len(primitive_features) < 2:
            return np.zeros(4, dtype=float)
        centers = primitive_features[:, :2]
        deltas = centers[:, None, :] - centers[None, :, :]
        distances = np.sqrt(np.sum(deltas * deltas, axis=-1))
        upper = distances[np.triu_indices(len(primitive_features), k=1)]
        angles = primitive_features[:, 4]
        angle_diffs = np.abs(angles[:, None] - angles[None, :])
        angle_upper = angle_diffs[np.triu_indices(len(primitive_features), k=1)]
        return np.array(
            [
                float(np.mean(upper)),
                float(np.std(upper)),
                float(np.mean(angle_upper)),
                float(np.std(angle_upper)),
            ]
        )
