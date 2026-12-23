"""cad_kit — the reusable build123d build/verify/export harness.

A part lives in ``src/part.py`` and exposes ``build() -> Part``.  The ``Part``
carries the solid(s) plus a list of dimensional *intents* (``expect`` calls).
The harness (``python -m cad_kit.harness``) can then:

  * verify   — measure the real B-rep and assert each intent (the whole point:
               precise dimensions are *measured back out of the solid*, not
               trusted from the input parameters)
  * step/stl — export print-ready / interchange meshes and exact STEP geometry
  * svg      — project line-drawing views (headless, no GL context needed)
  * report   — print + write the measured key dimensions

This is what a mesh kernel (OpenSCAD) cannot do: query the finished solid for a
named feature's exact size.  build123d sits on OpenCASCADE (B-rep), so it can.
"""
from .spec import (
    Check,
    Part,
    circle_radii,
    inch,
    mm,
    nearest_circle_diameter,
    size_x,
    size_y,
    size_z,
)

__all__ = [
    "Check",
    "Part",
    "circle_radii",
    "inch",
    "mm",
    "nearest_circle_diameter",
    "size_x",
    "size_y",
    "size_z",
]
