"""Synthetic geometry problem generation."""

from georeasonbench.generator.pipeline import DatasetGenerator, load_dataset
from georeasonbench.generator.primitives import Circle, Line, Point, Polygon, Triangle

__all__ = ["Circle", "DatasetGenerator", "Line", "Point", "Polygon", "Triangle", "load_dataset"]
