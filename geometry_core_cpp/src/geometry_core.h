#pragma once

#include <optional>
#include <utility>
#include <vector>

namespace geometry_core {

using Point = std::pair<double, double>;

double distance(const Point& a, const Point& b);
double angle_degrees(const Point& a, const Point& vertex, const Point& b);
double polygon_area(const std::vector<Point>& points);
std::optional<Point> line_intersection(const Point& a1, const Point& a2, const Point& b1, const Point& b2);

}  // namespace geometry_core
