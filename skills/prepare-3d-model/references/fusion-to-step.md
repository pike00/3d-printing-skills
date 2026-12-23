# Fusion to STEP

Convert a local Autodesk Fusion `.f3d` archive to STEP using `cadmpeg`, then
independently validate its solid geometry. Autodesk Fusion need not be installed.
STEP carries geometry, not the original Fusion sketches or feature timeline.
For Onshape, STL and OBJ imports are reference meshes and do not meet a request
for an editable solid. The `f3d` visualization executable is unrelated to `.f3d`
Fusion archives.

## Converter

Prefer an available `cadmpeg` executable. Otherwise, read the [official release
metadata](https://api.github.com/repos/cadmpeg/cadmpeg/releases/latest), download
the release archive matching `uname -sm` into a fresh temporary directory, verify
its SHA-256 against the paired published checksum, inspect its members, and
extract there. A permanent installation is unnecessary. Keep the source CAD file
local throughout conversion.

Tested on macOS ARM64 with cadmpeg v0.6.0 on 2026-10-03. Consult the
[official usage and support profiles](https://github.com/cadmpeg/cadmpeg) and the
installed executable's `--help` before relying on flags from another version.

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

Load the STEP with CadQuery/OpenCascade, a different geometry engine from the
converter. Run through `uv`; compare expected body/face counts and available
source bounds from the CADIR dump. Do not hardcode this session's dimensions or
assume every input has one body.

```sh
uv run --python 3.12 --with 'cadquery==2.8.0' python - "$STEP" "$SOURCE_JSON" <<'PY'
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
