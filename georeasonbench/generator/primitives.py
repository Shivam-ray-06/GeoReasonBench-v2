"""Geometry primitives used by the symbolic generator and renderer."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Iterable, List, Sequence

from georeasonbench import cpp_bridge


@dataclass(frozen=True)
class Point:
    label: str
    x: float
    y: float

    def xy(self) -> tuple[float, float]:
        return float(self.x), float(self.y)

    def distance_to(self, other: "Point") -> float:
        return cpp_bridge.distance(self.xy(), other.xy())


@dataclass(frozen=True)
class Line:
    label: str
    start: Point
    end: Point
    kind: str = "solid"

    def length(self) -> float:
        return self.start.distance_to(self.end)

    def slope(self) -> float | None:
        dx = self.end.x - self.start.x
        if abs(dx) < 1e-12:
            return None
        return (self.end.y - self.start.y) / dx


@dataclass(frozen=True)
class Circle:
    label: str
    center: Point
    radius: float
    kind: str = "solid"

    def area(self) -> float:
        return 3.141592653589793 * self.radius * self.radius


@dataclass(frozen=True)
class Triangle:
    label: str
    a: Point
    b: Point
    c: Point

    def points(self) -> List[Point]:
        return [self.a, self.b, self.c]

    def area(self) -> float:
        return cpp_bridge.polygon_area([point.xy() for point in self.points()])

    def side_lengths(self) -> dict[str, float]:
        return {
            f"{self.a.label}{self.b.label}": self.a.distance_to(self.b),
            f"{self.b.label}{self.c.label}": self.b.distance_to(self.c),
            f"{self.c.label}{self.a.label}": self.c.distance_to(self.a),
        }

    def angles(self) -> dict[str, float]:
        return {
            self.a.label: cpp_bridge.angle_degrees(self.b.xy(), self.a.xy(), self.c.xy()),
            self.b.label: cpp_bridge.angle_degrees(self.a.xy(), self.b.xy(), self.c.xy()),
            self.c.label: cpp_bridge.angle_degrees(self.a.xy(), self.c.xy(), self.b.xy()),
        }


@dataclass(frozen=True)
class Polygon:
    label: str
    vertices: List[Point]
    fill: str = "none"

    def area(self) -> float:
        return cpp_bridge.polygon_area([point.xy() for point in self.vertices])


@dataclass(frozen=True)
class Angle:
    label: str
    first: Point
    vertex: Point
    second: Point
    measure_degrees: float | None = None

    def measure(self) -> float:
        if self.measure_degrees is not None:
            return float(self.measure_degrees)
        return cpp_bridge.angle_degrees(self.first.xy(), self.vertex.xy(), self.second.xy())


@dataclass(frozen=True)
class Arc:
    label: str
    center: Point
    radius: float
    start_degrees: float
    end_degrees: float


@dataclass(frozen=True)
class Relationship:
    kind: str
    members: List[str]
    metadata: dict[str, float | str] = field(default_factory=dict)


Primitive = Point | Line | Circle | Triangle | Polygon | Angle | Arc


def primitive_to_dict(primitive: Primitive) -> dict:
    payload = asdict(primitive)
    payload["type"] = primitive.__class__.__name__
    return payload


def angle_degrees(first: Point, vertex: Point, second: Point) -> float:
    return cpp_bridge.angle_degrees(first.xy(), vertex.xy(), second.xy())


def polygon_area(points: Iterable[Point]) -> float:
    return cpp_bridge.polygon_area([point.xy() for point in points])


def are_parallel(line_a: Line, line_b: Line, tolerance: float = 1e-6) -> bool:
    slope_a = line_a.slope()
    slope_b = line_b.slope()
    if slope_a is None or slope_b is None:
        return slope_a is None and slope_b is None
    return abs(slope_a - slope_b) <= tolerance


def are_perpendicular(line_a: Line, line_b: Line, tolerance: float = 1e-6) -> bool:
    slope_a = line_a.slope()
    slope_b = line_b.slope()
    if slope_a is None:
        return abs(slope_b or 0.0) <= tolerance
    if slope_b is None:
        return abs(slope_a) <= tolerance
    return abs(slope_a * slope_b + 1.0) <= tolerance


def points_from_pairs(label_prefix: str, coords: Sequence[tuple[float, float]]) -> list[Point]:
    return [Point(f"{label_prefix}{idx + 1}", x, y) for idx, (x, y) in enumerate(coords)]
