# Repair reference — the escalation ladder

Meshes downloaded from email/Printables are usually a soup of disconnected shells with
holes, flipped normals, stray slivers, and sometimes **true non-manifold edges** (an edge
shared by 3+ faces). Fix with the lightest tier that works — never jump straight to
remeshing, which destroys surface detail.

## The ladder (stop at the first that closes the mesh)

1. **Diagnose first (1 second):** `admesh model.stl`
   Reports facet count, "Facets with N disconnected edges", holes, and volume. Tells you
   whether you even have a problem and how bad. admesh also auto-heals *nearby* facets
   (`--fill-holes`, `--normal-directions`) but leaves genuine non-manifold junctions.

2. **Local repair:** run the bundled helper on a copy or write a sibling export:
   `uv run --script "$SKILL_DIR/scripts/repair_mesh.py" model.stl --write --no-voxel`.
   Do not overwrite input by default. It reports repaired shells and unresolved
   edges. If surface change is acceptable, omit `--no-voxel` for the last-resort
   voxel tier. Compare the result's dimensions and shape before using it.

3. **True non-manifold edges:** use
   `uv run --script "$SKILL_DIR/scripts/nonmanifold_repair.py" model.stl`.
   PyMeshLab removes or splits faces at the defect, then closes resulting holes.
   Use `--split-vertices` for the split method, or `--max-hole` for a different
   repair cap. Inspect the resulting shape; repaired geometry is not guaranteed
   to be identical to the source.

4. **Last resort, mixed defects (may alter the sculpt):**
   `blender --background --python "$SKILL_DIR/scripts/make_manifold.py" -- in.stl out.stl`
   Needs `brew install --cask blender`. Runs the 3D-Print-Toolbox `Make Manifold`
   (`print3d_clean_non_manifold`) after remove-doubles + normal recalc. Most aggressive —
   it deletes/patches geometry to force closure. Use only when tiers 2–3 both fail.

## Why not just voxel-remesh everything?

The optional voxel tier can close difficult shells but can stair-step or
remove fine detail. Prefer `--no-voxel` and PyMeshLab when shape fidelity matters.

## Confirming a repair

```
uv run --with 'trimesh[easy]' python3 -c "import trimesh,sys; m=trimesh.load(sys.argv[1],force='mesh'); print('watertight',m.is_watertight,'bodies',m.body_count)" fixed.stl
```
Or re-run `admesh fixed.stl` and check disconnected-edge counts are 0.

## Overhang / thin-wall analysis — print-doctor

The old "no light CLI" gap is now filled by **`print-doctor`** (PyPI, MIT, active) — a
modern free replacement for the retired Netfabb pre-print checker. It runs 8 printability
checks (non-watertight, non-manifold edges, inverted normals, degenerate faces, thin walls
via ray-cast, overhangs, self-intersections, isolated slivers), scores 0–100, and emits
Markdown/HTML/**JSON** with CI-friendly exit codes (critical → exit 1).

```
uv run --with print-doctor print-doctor check model.stl --json
uv run --with print-doctor print-doctor check model.stl --format markdown
```

Pair it with **manifold3d** (below) for the repair half. Caveat: it's a small,
personal-maintained tool — validation is best-effort (ray-cast thickness is approximate),
so treat its numbers as a pre-flight signal, not a guarantee. GUI slicers (PrusaSlicer/Orca)
still show overhang/thin-wall interactively but don't emit them via CLI.

## manifold3d — the modern repair/CSG kernel

`manifold3d` (PyPI, Apache-2.0, v3.5.x) is a GPU-parallel geometry kernel that
**guarantees manifold output**. It's now embedded in OpenSCAD, Blender, Trimesh, and
Godot, so your existing Trimesh pipeline can already call into it. Use it for:

- **Repair** — `manifold3d.Mesh.merge(...)` fixes slightly non-manifold meshes losslessly.
- **Robust booleans** — `trimesh.boolean.union([...], engine='manifold')` for guaranteed-manifold CSG on arbitrary meshes.

```
uv run --with manifold3d --with 'trimesh[easy]' python3 -c "import trimesh,manifold3d; ..."
```

It is a repair/CSG kernel, **not** a printability checker — pair it with `print-doctor`
for the check half. The maintainer's guidance: prefer 3MF over STL (STL loses topology;
re-imported STL may not stay manifold).
