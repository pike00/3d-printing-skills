# Convert & inspect reference

Use approved, already-installed tools. `GEOMETRY_PYTHON` denotes the interpreter
in an existing environment with the libraries needed by the selected recipe.
Resolve mesh companion files within the approved input directory; do not let
linked assets fetch network resources or load arbitrary local files.

## Format conversion

### assimp — the broad mesh converter (STL/OBJ/PLY/GLB, 3MF-in)
```
assimp export in.stl out.glb        # convert; extension picks the target format
assimp info model.stl               # vertex/face counts, bbox, node tree
assimp listext                      # list supported extensions
```
- **Does NOT read STEP/CAD.** For STEP use cascadio (below).
- Keep patched — assimp has a steady heap-overflow CVE stream (CVE-2025-2750/2751/2756/2757/3158). Prefer trimesh when either tool suffices.

### cascadio — STEP/STP (CAD) → GLB
```
"$GEOMETRY_PYTHON" - <<'PY'
import cascadio, trimesh
cascadio.step_to_glb('part.step', 'part.glb', tol_linear=0.01)
m = trimesh.load('part.glb')   # trimesh can then re-export STL/OBJ/etc
PY
```
- **Unit gotcha (verified):** cascadio emits GLB in **meters** — a 20 mm STEP part lands as 0.02 in the GLB. Scale ×1000 for mm before exporting STL:
  `m.apply_scale(1000.0)` then `m.export('part.stl')`.
- This is why vendor CAD downloads (`.step`/`.stp`) that "look tiny" in a slicer need rescaling.

### trimesh — scripting-glue conversion (STL/OBJ/PLY/GLB/3MF)
```
"$GEOMETRY_PYTHON" -c "import trimesh,sys; trimesh.load(sys.argv[1],force='mesh').export(sys.argv[2])" in.obj out.stl
```
Use only for geometry when flattening is appropriate.

### lib3mf — full-fidelity 3MF (colors, build plates, metadata)
Use the approved `lib3mf` environment when you must preserve colors, plates or
metadata that simpler mesh converters flatten.

## Inspection (trimesh — the primary answer)

```
"$GEOMETRY_PYTHON" - "$FILE" <<'PY'
import sys, trimesh
m = trimesh.load(sys.argv[1], force='mesh')
print('watertight     ', m.is_watertight)
print('winding ok     ', m.is_winding_consistent)
print('bodies         ', m.body_count)
print('volume mm^3    ', round(m.volume, 2))
print('area  mm^2     ', round(m.area, 2))
print('AABB extents   ', m.extents.round(3).tolist())          # axis-aligned bbox
print('OBB extents    ', m.bounding_box_oriented.extents.round(3).tolist())  # tightest bbox
print('center of mass ', m.center_mass.round(3).tolist())
PY
```

**Min wall thickness** (slow — sample surface points, ray-cast inward):
```
import trimesh, numpy as np
m = trimesh.load('part.stl', force='mesh')
pts, _ = trimesh.sample.sample_surface(m, 2000)
th = trimesh.proximity.thickness(m, pts)   # per-point thickness
print('min wall ~', round(float(np.percentile(th, 1)), 2), 'mm')
```

For a thumbnail, use `f3d model.stl --output=thumbnail.png --resolution=1024,1024`.

**Quick "is it broken?"** — prefer `admesh model.stl` (see repair.md) for a one-second
human-readable defect report; use trimesh when you need the values programmatically.
