#include "geometry_core.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace geometry_core {

double distance(const Point& a, const Point& b) {
    const double dx = a.first - b.first;
    const double dy = a.second - b.second;
    return std::sqrt(dx * dx + dy * dy);
}

double angle_degrees(const Point& a, const Point& vertex, const Point& b) {
    const double v1x = a.first - vertex.first;
    const double v1y = a.second - vertex.second;
    const double v2x = b.first - vertex.first;
    const double v2y = b.second - vertex.second;
    const double n1 = std::sqrt(v1x * v1x + v1y * v1y);
    const double n2 = std::sqrt(v2x * v2x + v2y * v2y);
    if (n1 == 0.0 || n2 == 0.0) {
        throw std::invalid_argument("Angle is undefined for coincident points");
    }
    double cosine = (v1x * v2x + v1y * v2y) / (n1 * n2);
    cosine = std::max(-1.0, std::min(1.0, cosine));
    return std::acos(cosine) * 180.0 / M_PI;
}

double polygon_area(const std::vector<Point>& points) {
    if (points.size() < 3) {
        return 0.0;
    }
    double total = 0.0;
    for (std::size_t i = 0; i < points.size(); ++i) {
        const Point& p1 = points[i];
        const Point& p2 = points[(i + 1) % points.size()];
        total += p1.first * p2.second - p2.first * p1.second;
    }
    return std::abs(total) / 2.0;
}

std::optional<Point> line_intersection(const Point& a1, const Point& a2, const Point& b1, const Point& b2) {
    const double x1 = a1.first;
    const double y1 = a1.second;
    const double x2 = a2.first;
    const double y2 = a2.second;
    const double x3 = b1.first;
    const double y3 = b1.second;
    const double x4 = b2.first;
    const double y4 = b2.second;
    const double denominator = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4);
    if (std::abs(denominator) < 1e-12) {
        return std::nullopt;
    }
    const double det_a = x1 * y2 - y1 * x2;
    const double det_b = x3 * y4 - y3 * x4;
    const double px = (det_a * (x3 - x4) - (x1 - x2) * det_b) / denominator;
    const double py = (det_a * (y3 - y4) - (y1 - y2) * det_b) / denominator;
    return Point{px, py};
}

}  // namespace geometry_core
