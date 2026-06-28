#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "geometry_core.h"

namespace py = pybind11;

PYBIND11_MODULE(geometry_core, m) {
    m.doc() = "C++ geometry kernels for GeoReasonBench";
    m.def("distance", &geometry_core::distance, "Euclidean distance between two 2D points");
    m.def("angle_degrees", &geometry_core::angle_degrees, "Angle ABC in degrees, with the second point as vertex");
    m.def("polygon_area", &geometry_core::polygon_area, "Shoelace polygon area");
    m.def("line_intersection", &geometry_core::line_intersection, "Intersection of infinite lines, or None if parallel");
}
