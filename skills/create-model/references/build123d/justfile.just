# build123d part — build / verify / export recipes
#
# build123d sits on OpenCASCADE (a B-rep kernel), so the harness can measure the
# finished solid and verify exact dimensions — the thing OpenSCAD's mesh kernel
# can't do.  All commands run through uv (no manual venv).

run := "uv run python -m cad_kit.harness"

default:
    @just --list

# Measure the finished B-rep and assert every dimensional intent in src/part.py
verify:
    {{run}} verify

# Export exact B-rep geometry (STEP) — the source of truth for dimensions / CAD handoff
step:
    {{run}} step

# Export print-ready mesh (STL)
stl:
    {{run}} stl

# Headless projected line-drawing views (SVG, no GL context needed)
svg:
    {{run}} svg

# Shaded, lit PNG render per shape (vtk). xvfb-run supplies a GL context headlessly.
render:
    xvfb-run -a {{run}} render

# Print + write the measured key dimensions (export/measurements.md)
report:
    {{run}} report

# Everything: STEP + STL + SVG, then verify (nonzero exit if a check fails)
all:
    {{run}} all

# First-time / refresh dependency sync (build123d pulls large OCCT wheels)
sync:
    uv sync

# Remove generated artifacts (keeps src/ + committed images)
clean:
    rm -f export/*.stl export/*.step export/measurements.md images/*-iso.svg
