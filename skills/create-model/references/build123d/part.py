"""Template example part — a rounded spacer block with a through bore.

This is the file you edit per device:
  1. set the parameters,
  2. build the solid in ``build()`` using build123d,
  3. declare what it MUST measure with ``p.expect(...)`` / ``p.expect_circle(...)``.

The harness then measures the finished solid and fails if reality drifts from
intent.  Replace this body with your real part; keep the build()->Part shape.
"""
from build123d import Axis, Cylinder, Box, fillet

from cad_kit import Part, size_x, size_y, size_z

# ----------------------------------------------------------------------------
#  PARAMETERS (edit these)
# ----------------------------------------------------------------------------
length = 60.0
width = 40.0
height = 12.0
corner_r = 6.0
bore_d = 10.0


def build() -> Part:
    block = Box(length, width, height)
    # round the four vertical edges
    block = fillet(block.edges().filter_by(Axis.Z), corner_r)
    # drill a centred through-bore (slightly over-long so the cut is clean)
    solid = block - Cylinder(bore_d / 2, height + 2)

    p = Part(solid, name="spacer")
    p.expect("length (X)", size_x, length, tol=0.05)
    p.expect("width (Y)", size_y, width, tol=0.05)
    p.expect("height (Z)", size_z, height, tol=0.05)
    p.expect_circle("bore ⌀", bore_d, tol=0.05)
    return p
