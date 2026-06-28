"""Dependency-light SVG renderer for generated geometry scenes."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Iterable

from georeasonbench.generator.primitives import Circle, Line, Point, Polygon, Triangle
from georeasonbench.generator.schema import Scene


class SVGRenderer:
    def __init__(self, width: int = 640, height: int = 480, padding: int = 52):
        self.width = width
        self.height = height
        self.padding = padding

    def render(self, scene: Scene, output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(self.to_svg(scene), encoding="utf-8")
        return output

    def to_svg(self, scene: Scene) -> str:
        points = list(self._collect_points(scene))
        min_x = min(point.x for point in points) if points else -1.0
        max_x = max(point.x for point in points) if points else 1.0
        min_y = min(point.y for point in points) if points else -1.0
        max_y = max(point.y for point in points) if points else 1.0

        for primitive in scene.primitives:
            if isinstance(primitive, Circle):
                min_x = min(min_x, primitive.center.x - primitive.radius)
                max_x = max(max_x, primitive.center.x + primitive.radius)
                min_y = min(min_y, primitive.center.y - primitive.radius)
                max_y = max(max_y, primitive.center.y + primitive.radius)

        span_x = max(max_x - min_x, 1.0)
        span_y = max(max_y - min_y, 1.0)
        scale = min((self.width - 2 * self.padding) / span_x, (self.height - 2 * self.padding) / span_y)

        def tx(point: Point) -> tuple[float, float]:
            x = self.padding + (point.x - min_x) * scale
            y = self.height - self.padding - (point.y - min_y) * scale
            return x, y

        elements: list[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}">',
            "<rect width=\"100%\" height=\"100%\" fill=\"#fbfcfe\"/>",
            "<style>text{font-family:Inter,Arial,sans-serif;font-size:16px;fill:#16202a}.label{font-weight:650}.measure{font-size:14px;fill:#28536b}</style>",
        ]

        for primitive in scene.primitives:
            if isinstance(primitive, Triangle):
                coords = " ".join(f"{tx(point)[0]:.2f},{tx(point)[1]:.2f}" for point in primitive.points())
                elements.append(f'<polygon points="{coords}" fill="#fff7e6" stroke="#1d3557" stroke-width="3"/>')
                for point in primitive.points():
                    elements.extend(self._label_point(point, tx))
            elif isinstance(primitive, Polygon):
                coords = " ".join(f"{tx(point)[0]:.2f},{tx(point)[1]:.2f}" for point in primitive.vertices)
                fill = html.escape(primitive.fill)
                elements.append(f'<polygon points="{coords}" fill="{fill}" stroke="#1d3557" stroke-width="3"/>')
                for point in primitive.vertices:
                    elements.extend(self._label_point(point, tx))
            elif isinstance(primitive, Circle):
                cx, cy = tx(primitive.center)
                radius = primitive.radius * scale
                elements.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{radius:.2f}" fill="#eef7f2" stroke="#1b4332" stroke-width="3"/>')
                elements.extend(self._label_point(primitive.center, tx))
            elif isinstance(primitive, Line):
                x1, y1 = tx(primitive.start)
                x2, y2 = tx(primitive.end)
                dash = ' stroke-dasharray="8 8"' if primitive.kind == "dashed" else ""
                elements.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#263238" stroke-width="3"{dash}/>')
                if primitive.start.label[:1].isupper():
                    elements.extend(self._label_point(primitive.start, tx))
                if primitive.end.label[:1].isupper():
                    elements.extend(self._label_point(primitive.end, tx))

        elements.extend(self._measure_labels(scene, tx))
        elements.append("</svg>")
        return "\n".join(elements)

    def _collect_points(self, scene: Scene) -> Iterable[Point]:
        for primitive in scene.primitives:
            if isinstance(primitive, Triangle):
                yield from primitive.points()
            elif isinstance(primitive, Polygon):
                yield from primitive.vertices
            elif isinstance(primitive, Circle):
                yield primitive.center
            elif isinstance(primitive, Line):
                yield primitive.start
                yield primitive.end

    def _label_point(self, point: Point, tx) -> list[str]:
        x, y = tx(point)
        return [
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="#111827"/>',
            f'<text class="label" x="{x + 8:.2f}" y="{y - 8:.2f}">{html.escape(point.label)}</text>',
        ]

    def _measure_labels(self, scene: Scene, tx) -> list[str]:
        labels: list[str] = []
        angle_labels = scene.annotations.get("angle_labels", {})
        side_labels = scene.annotations.get("side_labels", {})
        template = scene.annotations.get("template")

        if template == "triangle_missing_angle":
            anchors = {"A": Point("", 0.38, 0.28), "B": Point("", 4.25, 0.28), "C": Point("", 2.05, 2.0)}
            for label, value in angle_labels.items():
                x, y = tx(anchors[label])
                text = f"{value} deg" if isinstance(value, (int, float)) else str(value)
                labels.append(f'<text class="measure" x="{x:.2f}" y="{y:.2f}">{html.escape(label)}={html.escape(text)}</text>')

        if side_labels:
            for idx, (label, value) in enumerate(side_labels.items()):
                labels.append(f'<text class="measure" x="24" y="{32 + idx * 22}">{html.escape(label)}: {html.escape(str(value))}</text>')

        if template == "parallel_transversal":
            labels.append('<text class="measure" x="430" y="162">x</text>')
            labels.append('<text class="measure" x="350" y="335">y=?</text>')

        return labels
