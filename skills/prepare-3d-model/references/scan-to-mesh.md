# Photogrammetry (photos → mesh)

Turn overlapping photos of a physical object into a scaled mesh for
inspection, cleanup or adoption. A scan preserves visible shape; it does not
recover editable CAD intent or guarantee measurements.

## Capture best practice (get this right or the mesh fails)

Photogrammetry quality is decided at capture time; no reconstruction fixes bad
input.

- **Lighting:** diffuse, even, shadow-free. Overcast outside or a soft light
  box. No specular glare on glossy parts (dust them with matte powder / spray
  or dulling spray, or pick matte objects) — shiny surfaces break keypoint
  matching.
- **Overlap:** 60–80% overlap between adjacent frames. Move the camera (or the
  object on a turntable) a little between shots; do **not** just rotate in
  place for a flat object.
- **Coverage:** two full passes around the object at different heights (low +
  high tilt), then top and bottom. Leave nothing un-photographed — missing
  areas become holes.
- **Texture detail:** stationary, in-focus, non-blurred frames help. Fixed
  focal length (no zoom changes mid-run). Use a flat target with a printed
  ruler / calibration scale in a few shots if absolute scale matters.
- **Count:** 30–80 good frames is a comfortable range for a hand-sized part;
  more for complex geometry. Garbage in, garbage out — trim blurred/glary
  frames before reconstructing.

## Reconstruction pipeline

Check installed tools and their host/GPU requirements before choosing a route.
Install only what the selected route needs.

### Route A — COLMAP CLI (scriptable, reproducible, headless-capable)

COLMAP does Structure-from-Motion (sparse) then Multi-View Stereo (dense),
exporting geometry to clean up in [mesh repair](repair.md).

Install (Homebrew, ARM64):
```
brew install colmap
```

Basic run over an image folder:
```
mkdir -p sparse
colmap feature_extractor   --database_path db.db --image_path ./images
colmap exhaustive_matcher  --database_path db.db
colmap mapper              --database_path db.db --image_path ./images --output_path ./sparse
colmap model_converter     --input_path ./sparse/0 --output_path ./sparse --output_type TXT
```

This yields the sparse SfM model. The dense MVS step
(`colmap image_undistorter` + `colmap patch_match_stereo` + `colmap stereo_fusion`)
is heavier and finicky; most people stop at the sparse/PLY or hand the
undistorted model to OpenMVS. Full flags are COLMAP-version dependent — check
`colmap --help` for your version rather than trusting a fixed recipe.

### Route B — Meshroom (GUI, AliceVision)

On a [supported system](https://alicevision.org/#meshroom), connect image
matching through dense reconstruction in the node graph, run it, and locate
the textured OBJ and its companion assets. Use a known scale in the source
frames. Check the current platform and GPU requirements before installing;
available capture tools and dense reconstruction support differ by host.

### After either route

The raw OBJ, PLY or point cloud may have an open base, noise, and references to
texture files. Measure against a known dimension before preparing it for print.

1. Check the units, size, body count and watertightness with
   [the mesh inspection tools](convert-inspect.md).
2. Seal a scan's open bottom when a solid is intended. Use the
   [repair ladder](repair.md) for small holes. For a clean planar base, trim
   and cap the surface or add a base with a [mesh boolean](orient-mesh.md#mesh-booleans).
3. Reduce an unnecessarily dense mesh only on a new copy. Choose a tolerance
   appropriate to the part and recheck the surface and dimensions afterward.
4. Orient the result if requested and recheck it before preparing a print.

## Importing into the repo

Once you have a clean, watertight, scaled STL, bring it in the same way as any
downloaded mesh:

- Use the **`create-model`** skill in **`import-stl`** mode (STL is the source),
  or
- If the object needs precision fit (it mates with another part), consider
  **reverse-engineering** it as a parametric `create-model` (build123d / OpenSCAD /
  SolidCraft) model instead of printing the noisy scan directly — a scan is reference
  geometry, not a guaranteed dimension.

## Security

Keep texture references with the model as data. Follow the
[untrusted input rules](../SKILL.md) when parsing or converting reconstructions.
