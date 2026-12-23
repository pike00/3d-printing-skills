"""The contract between a part module and the harness, plus measurement helpers.

A part module's ``build()`` returns a ``Part``: one main solid, optional extra
solids (e.g. a separate plug), and a list of dimensional ``Check``s declared
with ``part.expect(...)`` / ``part.expect_circle(...)``.

Every measurement helper here reads the *finished B-rep* (bounding boxes, circle
edges), so a check fails when the modelled solid does not actually measure what
the author intended — catching booleans/fillets that silently changed a size.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from build123d import GeomType, Shape

MM = 25.4


def mm(x: float) -> float:
    """Identity — present for symmetry with ``inch`` and to read intent."""
    return x


def inch(x: float) -> float:
    return x * MM


# ---------------------------------------------------------------------------
#  Measurement helpers (operate on the finished solid)
# ---------------------------------------------------------------------------
def size_x(shape: Shape) -> float:
    return shape.bounding_box().size.X


def size_y(shape: Shape) -> float:
    return shape.bounding_box().size.Y


def size_z(shape: Shape) -> float:
    return shape.bounding_box().size.Z


def circle_radii(shape: Shape) -> list[float]:
    """Sorted radii of every circular edge in the solid."""
    rs = [e.radius for e in shape.edges().filter_by(GeomType.CIRCLE)]
    return sorted(rs)


def nearest_circle_diameter(shape: Shape, target_d: float) -> float:
    """Diameter of the circular edge whose diameter is closest to ``target_d``.

    Lets a part assert "there is a bore of ⌀X" robustly: we find the circle the
    author means by proximity, then report its *measured* diameter so a real
    drift (e.g. ⌀25.27 came out ⌀24.9) shows up in the verify table.
    """
    rs = circle_radii(shape)
    if not rs:
        return float("nan")
    return 2.0 * min(rs, key=lambda r: abs(2.0 * r - target_d))


# ---------------------------------------------------------------------------
#  Checks
# ---------------------------------------------------------------------------
@dataclass
class Check:
    name: str
    expected: float
    tol: float
    measure: Callable[[Shape], float]

    def evaluate(self, shape: Shape) -> tuple[float, bool]:
        got = self.measure(shape)
        return got, abs(got - self.expected) <= self.tol


@dataclass
class Part:
    """A modelled part plus its dimensional intent."""

    shape: Shape
    name: str = "part"
    checks: list[Check] = field(default_factory=list)
    extras: dict[str, Shape] = field(default_factory=dict)

    def expect(
        self,
        name: str,
        measure: Callable[[Shape], float],
        expected: float,
        tol: float = 0.1,
    ) -> "Part":
        """Declare a dimensional intent measured by an arbitrary callable."""
        self.checks.append(Check(name, expected, tol, measure))
        return self

    def expect_circle(self, name: str, diameter: float, tol: float = 0.1) -> "Part":
        """Declare that a circular feature of ``diameter`` exists in the solid."""
        self.checks.append(
            Check(name, diameter, tol, lambda s: nearest_circle_diameter(s, diameter))
        )
        return self

    def add(self, name: str, shape: Shape) -> "Part":
        """Attach an extra solid (exported alongside the main one)."""
        self.extras[name] = shape
        return self
