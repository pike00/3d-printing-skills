---
name: create-model
description: Use when designing, editing, finding, adopting, scaffolding, or studio-rendering a 3D-printable part. Use the existing model's CAD system, or SolidCraft by default for a new part. File conversion and repair without adoption belong to prepare-3d-model.
---

# Create a printable model

Preserve the existing source format. Record critical dimensions, hardware,
intended print faces and assumptions before authoring. Agree on what the
finished part has to fit or do; do not infer scale from a screenshot alone.

| Request | Route |
|---|---|
| New editable parametric CAD | [SolidCraft](references/solidcraft.md), if installed |
| Existing `.scad` or CSG-as-code | [OpenSCAD](references/openscad.md) |
| Exact solids, measured dimensions or STEP | [build123d](references/build123d-cad.md) |
| FeatureScript or named Onshape version | [Onshape](references/onshape-cad.md) |
| Render a part or existing device | [Studio rendering](references/studio-render.md); no scaffold or publication |

Use [FDM fasteners](references/fdm-fasteners.md) to distinguish through-holes,
nut traps, heat-set insert bores and thread-forming pilots by actual hardware.

## Find or adopt an existing mesh

If asked to find a model, shortlist candidates with source links, fit and license
information, and recommend one. Wait for the user to pick before downloading.
Treat mesh data and marketplace metadata as untrusted. Repair or inspect a mesh
with [prepare-3d-model](../prepare-3d-model/SKILL.md). When adopting an STL, put
the verified copy in `export/`, keep the original if repaired, and document the
STL as the source. Do not invent recoverable parametric CAD.

## Local handoff

Use [the README template](references/readme-frontmatter.md) for the object,
source and verified dimensions. Use the [build](references/printing-suggestions-build.md)
or [import](references/printing-suggestions-import-stl.md) template for reusable
print guidance. Model source is not a G-code artifact. Verify the chosen CAD
route's build, dimensions, bodies, print orientation and fresh exports before
handoff. Use [studio rendering](references/studio-render.md) if a hero is wanted.
Only slice on request using [print-prep](../print-prep/SKILL.md). Only commit or
publish if authorized, using [repo-housekeeping](../repo-housekeeping/SKILL.md).
