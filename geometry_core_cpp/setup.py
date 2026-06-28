from pybind11.setup_helpers import Pybind11Extension, build_ext
from setuptools import setup


ext_modules = [
    Pybind11Extension(
        "geometry_core",
        ["src/bindings.cpp", "src/geometry_core.cpp"],
        cxx_std=17,
    )
]


setup(
    name="geometry_core",
    version="0.1.0",
    description="C++ geometry kernels for GeoReasonBench",
    ext_modules=ext_modules,
    cmdclass={"build_ext": build_ext},
    zip_safe=False,
    python_requires=">=3.10",
)
