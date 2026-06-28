"""Optional bridge to the C++ geometry kernel.

The Python project runs without the extension. When ``geometry_core`` is built
with pybind11, these functions dispatch to C++; otherwise they use equivalent
pure-Python implementations.
"""

from __future__ import annotations

import math
from typing import Iterable, Sequence, Tuple

PointLike = Tuple[float, float]

try:  # pragma: no cover - depends on local extension build
    import geometry_core as _geometry_core
except ImportError:  # pragma: no cover - expected in minimal envs
    _geometry_core = None


def using_cpp() -> bool:
    return _geometry_core is not None


def _xy(point: Sequence[float]) -> PointLike:
    return float(point[0]), float(point[1])


def distance(a: Sequence[float], b: Sequence[float]) -> float:
    ax, ay = _xy(a)
    bx, by = _xy(b)
    if _geometry_core is not None:
        return float(_geometry_core.distance((ax, ay), (bx, by)))
    return math.hypot(ax - bx, ay - by)


def angle_degrees(a: Sequence[float], vertex: Sequence[float], b: Sequence[float]) -> float:
    ax, ay = _xy(a)
    vx, vy = _xy(vertex)
    bx, by = _xy(b)
    if _geometry_core is not None:
        return float(_geometry_core.angle_degrees((ax, ay), (vx, vy), (bx, by)))

    v1 = (ax - vx, ay - vy)
    v2 = (bx - vx, by - vy)
    n1 = math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 == 0.0 or n2 == 0.0:
        raise ValueError("Angle is undefined for coincident points")
    cosine = (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)
    cosine = max(-1.0, min(1.0, cosine))
    return math.degrees(math.acos(cosine))


def polygon_area(points: Iterable[Sequence[float]]) -> float:
    coords = [_xy(point) for point in points]
    if len(coords) < 3:
        return 0.0
    if _geometry_core is not None:
        return float(_geometry_core.polygon_area(coords))

    total = 0.0
    for idx, (x1, y1) in enumerate(coords):
        x2, y2 = coords[(idx + 1) % len(coords)]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2.0


def line_intersection(
    a1: Sequence[float],
    a2: Sequence[float],
    b1: Sequence[float],
    b2: Sequence[float],
) -> PointLike | None:
    p1 = _xy(a1)
    p2 = _xy(a2)
    p3 = _xy(b1)
    p4 = _xy(b2)
    if _geometry_core is not None:
        result = _geometry_core.line_intersection(p1, p2, p3, p4)
        return None if result is None else (float(result[0]), float(result[1]))

    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denominator = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denominator) < 1e-12:
        return None
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denominator
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denominator
    return px, py
