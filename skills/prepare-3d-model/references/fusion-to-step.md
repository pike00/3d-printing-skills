# Fusion to STEP

Convert a local Autodesk Fusion `.f3d` archive to STEP using `cadmpeg`, then
independently validate its solid geometry. Autodesk Fusion need not be installed.
STEP carries geometry, not the original Fusion sketches or feature timeline.
For Onshape, STL and OBJ imports are reference meshes and do not meet a request
for an editable solid. The `f3d` visualization executable is unrelated to `.f3d`
Fusion archives.

## Converter

Use an existing `cadmpeg` executable previously approved by the operator. Set
`CADMPEG` to that absolute path, not to a file alongside a downloaded model.
Check the installed version's supported operations before use. If it is
unavailable, request a STEP from the source application or report the
conversion is blocked. Do not fetch or unpack converter releases in this workflow.

## Conversion

Locate the actual file first; a screenshot or Onshape attachment tab is not the
archive. When the user has downloaded it, search Downloads before asking for it.
Choose new output paths and preserve the original. Set `CADMPEG`, `INPUT`, `STEP`,
`REPORT`, and `SOURCE_JSON` to the executable and absolute file paths.

```sh
"$CADMPEG" inspect "$INPUT"
"$CADMPEG" convert "$INPUT" --no-salvage --limits service \
  --report "$REPORT" -o "$STEP"
"$CADMPEG" dump "$INPUT" --no-salvage --limits service -o "$SOURCE_JSON"
"$CADMPEG" check "$STEP" --limits service
```

Do not accept an empty export or enable salvage merely to obtain a file.
Inspect the conversion report's `decode_report`, `check_report`, and
`export.losses`; successful file creation alone does not establish fidelity.

If conversion refuses solely because Fusion feature-history reconstruction
fails, inspect each finding before considering `--allow-errors`. In the tested
file, two findings concerned historical Extrude start/extent parameters and one
concerned an ASM history state chain; no solid-geometry failures were reported.
Such a retry can be appropriate for STEP, which omits that history. Use fresh
STEP/report paths, and require the independent checks below. Never apply this
exception to geometry, topology, units, missing bodies, or unexplained findings.

## Independent verification

Load the STEP with independently installed, operator-approved CadQuery/OpenCascade.
Set `GEOMETRY_PYTHON` to the interpreter of that existing environment. Compare
body and face counts and available source bounds from the CADIR dump; do not
assume every input has one body.

```sh
"$GEOMETRY_PYTHON" - "$STEP" "$SOURCE_JSON" <<'PY'
import json
import sys
import cadquery as cq

source = json.load(open(sys.argv[2]))
shape = cq.Compound.makeCompound(cq.importers.importStep(sys.argv[1]).vals())
solids = shape.Solids()
box = shape.BoundingBox()
assert source["units"]["length"] == "millimeter"
assert shape.isValid() and solids
assert len(solids) == len(source["model"]["bodies"])
assert len(shape.Faces()) == len(source["model"]["faces"])
assert all(shell.Closed() for shell in shape.Shells())
assert all(solid.Volume() > 0 for solid in solids)
print(json.dumps({"valid": True, "solids": len(solids),
    "faces": len(shape.Faces()), "dimensions_mm": [box.xlen, box.ylen, box.zlen],
    "bounds_mm": [[box.xmin, box.ymin, box.zmin],
                  [box.xmax, box.ymax, box.zmax]],
    "volume_mm3": sum(solid.Volume() for solid in solids)}, indent=2))
PY
```

Use `Shell.Closed()`, not `isClosed()`. Compare the measured bounds with
`native.f3d.design_body_bounds` when available, accounting for placements and
multiple bodies. For the tested single-body file, maximum bound error was below
0.001 mm. If source bounds cannot be resolved, state that limitation instead of
claiming measured parity. If validation fails, investigate or report the blocker;
do not deliver the export as a verified editable solid.

## Handoff

Save the validated STEP at the user's requested location or beside the download,
without overwriting existing files. Verify the delivered copy matches the checked
file. Provide its local link, verified body count and dimensions, and the history
limitation. In an open Onshape document, use **+ > Import** at the bottom left.
Claim a successful Onshape import only after actually checking one.

Sources: [Onshape supported formats](https://cad.onshape.com/help/Content/File/supported_file_formats.htm),
[Onshape importing files](https://cad.onshape.com/help/Content/Document/importing_files.htm),
[CadQuery import/export](https://cadquery.readthedocs.io/en/latest/importexport.html),
[CadQuery shape API](https://cadquery.readthedocs.io/en/latest/classreference.html).
