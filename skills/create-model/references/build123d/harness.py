"""CLI harness: load src/part.py, then verify / export / render it.

    python -m cad_kit.harness verify     # measure the solid, assert every intent
    python -m cad_kit.harness step        # export/<name>.step  (exact B-rep)
    python -m cad_kit.harness stl         # export/<name>.stl   (print mesh)
    python -m cad_kit.harness svg         # images/<name>-iso.svg (line drawing)
    python -m cad_kit.harness report      # measured key dimensions -> stdout + md
    python -m cad_kit.harness all         # step + stl + svg + verify

Driven by the justfile; you rarely call it directly.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
EXPORT = ROOT / "export"
IMAGES = ROOT / "images"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def load_part():
    import part  # src/part.py

    p = part.build()
    return p


def _all_shapes(p):
    yield p.name, p.shape
    for name, shape in p.extras.items():
        yield f"{p.name}-{name}", shape


# ---------------------------------------------------------------------------
def cmd_verify(p) -> int:
    # structural sanity first: each exported shape should be one valid solid
    struct_ok = True
    for name, shape in _all_shapes(p):
        n = len(shape.solids())
        valid = bool(shape.is_valid)
        good = valid and n == 1
        struct_ok = struct_ok and good
        print(f"  [{'ok' if good else 'XX'}] {name}: {n} solid(s), valid={valid}")
    print()

    if not p.checks:
        print("no dimensional checks declared in src/part.py", file=sys.stderr)
        return 0 if struct_ok else 1
    rows = []
    ok = True
    for c in p.checks:
        got, passed = c.evaluate(p.shape)
        ok = ok and passed
        rows.append((c.name, c.expected, got, c.tol, passed))

    name_w = max(len(r[0]) for r in rows)
    print(f"  {'check'.ljust(name_w)}   expected     measured   tol    result")
    print(f"  {'-' * name_w}   --------     --------   ----   ------")
    for name, exp, got, tol, passed in rows:
        mark = "PASS" if passed else "FAIL"
        print(
            f"  {name.ljust(name_w)}   {exp:8.3f}   {got:10.3f}   ±{tol:<4.2f}  {mark}"
        )
    print()
    print(f"{'OK' if ok else 'FAILED'}: {sum(r[4] for r in rows)}/{len(rows)} checks passed")
    return 0 if (ok and struct_ok) else 1


def cmd_step(p) -> int:
    from build123d import export_step

    EXPORT.mkdir(exist_ok=True)
    for name, shape in _all_shapes(p):
        path = EXPORT / f"{name}.step"
        export_step(shape, str(path))
        print(f"wrote {path}")
    return 0


def cmd_stl(p) -> int:
    from build123d import export_stl

    EXPORT.mkdir(exist_ok=True)
    for name, shape in _all_shapes(p):
        path = EXPORT / f"{name}.stl"
        export_stl(shape, str(path))
        print(f"wrote {path}")
    return 0


def cmd_svg(p) -> int:
    """Headless projected line drawing (visible + hidden edges) per shape."""
    from build123d import ExportSVG, LineType

    IMAGES.mkdir(exist_ok=True)
    wrote = 0
    for name, shape in _all_shapes(p):
        try:
            visible, hidden = shape.project_to_viewport(
                viewport_origin=(120, -160, 120),
                viewport_up=(0, 0, 1),
                look_at=shape.bounding_box().center(),
            )
            exporter = ExportSVG(scale=2)
            exporter.add_layer("visible", line_weight=0.35)
            exporter.add_layer(
                "hidden", line_weight=0.2, line_type=LineType.ISO_DOT
            )
            exporter.add_shape(visible, layer="visible")
            exporter.add_shape(hidden, layer="hidden")
            path = IMAGES / f"{name}-iso.svg"
            exporter.write(str(path))
            print(f"wrote {path}")
            wrote += 1
        except Exception as exc:  # noqa: BLE001 - SVG is a nice-to-have, never fatal
            print(f"svg skipped for {name}: {exc}", file=sys.stderr)
    return 0


def _vtk_render(stl_path: str, out_path: str) -> None:
    """Shaded, lit PNG of a mesh via vtk. Needs an OpenGL context — on a headless
    host run the recipe under `xvfb-run` (the justfile `render` target does this)."""
    import vtk

    reader = vtk.vtkSTLReader()
    reader.SetFileName(stl_path)
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputConnection(reader.GetOutputPort())
    normals.SetFeatureAngle(50)
    normals.SplittingOn()

    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normals.GetOutputPort())
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    prop = actor.GetProperty()
    prop.SetColor(0.80, 0.82, 0.86)        # cool light-grey plastic
    prop.SetAmbient(0.18)
    prop.SetDiffuse(0.85)
    prop.SetSpecular(0.35)
    prop.SetSpecularPower(25)
    prop.SetInterpolationToPhong()

    ren = vtk.vtkRenderer()
    ren.SetBackground(0.96, 0.97, 0.98)
    ren.SetBackground2(0.86, 0.89, 0.93)
    ren.GradientBackgroundOn()
    ren.AddActor(actor)
    ren.AutomaticLightCreationOff()
    for pos, intensity in (((1, -1, 1.2), 1.0), ((-1, -0.5, 0.6), 0.45), ((0.2, 1, 0.8), 0.3)):
        light = vtk.vtkLight()
        light.SetPosition(*pos)
        light.SetFocalPoint(0, 0, 0)
        light.SetIntensity(intensity)
        light.SetLightTypeToSceneLight()
        ren.AddLight(light)

    renwin = vtk.vtkRenderWindow()
    renwin.SetMultiSamples(8)
    renwin.AddRenderer(ren)
    renwin.SetSize(1100, 900)

    ren.ResetCamera()
    cam = ren.GetActiveCamera()
    b = actor.GetBounds()
    cx, cy, cz = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2
    diag = ((b[1] - b[0]) ** 2 + (b[3] - b[2]) ** 2 + (b[5] - b[4]) ** 2) ** 0.5
    d = diag * 1.5
    cam.SetFocalPoint(cx, cy, cz)
    cam.SetPosition(cx + d * 0.7, cy - d * 1.0, cz + d * 0.55)  # front-right, above
    cam.SetViewUp(0, 0, 1)                                       # Z up
    cam.Zoom(1.2)
    ren.ResetCameraClippingRange()

    renwin.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(renwin)
    w2i.Update()
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(out_path)
    writer.SetInputConnection(w2i.GetOutputPort())
    writer.Write()


def cmd_render(p) -> int:
    """Shaded, lit PNG per shape (run via `just render`, which adds xvfb)."""
    cmd_stl(p)  # ensure meshes exist to render from
    IMAGES.mkdir(exist_ok=True)
    for name, shape in _all_shapes(p):
        stl, png = EXPORT / f"{name}.stl", IMAGES / f"{name}.png"
        try:
            _vtk_render(str(stl), str(png))
            print(f"wrote {png}")
        except Exception as exc:  # noqa: BLE001
            print(f"render failed for {name}: {exc}\n"
                  f"  (need an OpenGL context — run `just render`, not the bare command)",
                  file=sys.stderr)
            return 1
    return 0


def cmd_report(p) -> int:
    """Measured key dimensions: overall envelope + volume per shape, plus the
    verified feature dimensions.  (We report the *checked* features rather than
    every circular edge — revolved/faceted fillets emit hundreds of near-circle
    edges that would bury the signal.)"""
    EXPORT.mkdir(exist_ok=True)
    lines = [f"# {p.name} — measured dimensions (mm)", ""]
    for name, shape in _all_shapes(p):
        bb = shape.bounding_box()
        lines += [
            f"## {name}",
            f"- bounding box: {bb.size.X:.2f} × {bb.size.Y:.2f} × {bb.size.Z:.2f}",
            f"- volume: {shape.volume / 1000:.2f} cc",
            "",
        ]
    if p.checks:
        lines += ["## verified features (on " + p.name + ")", ""]
        for c in p.checks:
            got, passed = c.evaluate(p.shape)
            lines.append(f"- {c.name}: {got:.3f}  (intent {c.expected:.3f} ±{c.tol})"
                         f"{'' if passed else '  ** DRIFT **'}")
        lines.append("")
    text = "\n".join(lines)
    print(text)
    out = EXPORT / "measurements.md"
    out.write_text(text)
    print(f"wrote {out}", file=sys.stderr)
    return 0


def cmd_all(p) -> int:
    rc = 0
    rc |= cmd_step(p)
    rc |= cmd_stl(p)
    rc |= cmd_svg(p)
    print()
    rc |= cmd_verify(p)
    return rc


COMMANDS = {
    "verify": cmd_verify,
    "step": cmd_step,
    "stl": cmd_stl,
    "svg": cmd_svg,
    "render": cmd_render,
    "report": cmd_report,
    "all": cmd_all,
}


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "verify"
    if cmd not in COMMANDS:
        print(f"unknown command {cmd!r}; choose from {', '.join(COMMANDS)}", file=sys.stderr)
        return 2
    p = load_part()
    return COMMANDS[cmd](p)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
