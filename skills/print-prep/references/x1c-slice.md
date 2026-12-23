# Slice an X1C job into files

Use a trusted OrcaSlicer installation, compatible CLI, an intended STL, and
explicit local machine, process, and filament profiles for the X1C and actual
nozzle/bed. No profiles, start/end G-code, or credentials are bundled. Confirm
profile inheritance and leave printer/slicer safety settings intact. Prefer STL
geometry rather than embedded settings from a downloaded project. Do not enable
untrusted project scripts or post-processing.

## Job and confirmation

1. Resolve the STL, material, optional requested color, quality, supports, and
   orientation. Preserve the chosen print face, and do not claim a named pose
   was satisfied just because the slicer could arrange the part.
2. Verify the exact input mesh with [prepare-3d-model](../../prepare-3d-model/SKILL.md).
   Use [Bambuddy](bambuddy-inventory.md) for live inventory if configured; otherwise
   record `unknown`. Never remap material automatically.
3. Show the job and require confirmation unless the user explicitly selected or
   accepted material and quality, there is no named orientation constraint, the
   completed build/import STL passed inspection, and live inventory matches.
   For a structured brief, [slice_brief.py](../scripts/slice_brief.py) defines
   the schema and `should_skip_confirm`. Set `intent_fully_specified` from the
   current request, test a proposed `confirm: skipped`, and retain
   `confirm: required` whenever the gate returns false. A saved brief is not
   proof of current tray contents or permission to send.

## Slice and check

Use the installed OrcaSlicer CLI's `--help` for the selected version. On versions
with these options, create a new output directory and supply all three files
explicitly; variables are local paths set by the operator:

```sh
out=$(mktemp -d)
"$ORCA_SLICER" --load-settings "$machine;$process" --load-filaments "$filament" \
  --arrange 1 --slice 0 --export-3mf job.gcode.3mf --outputdir "$out" "$stl"
```

Do not add uninstructed preset edits, custom G-code or profile overrides. If the
CLI does not support this flow, use the installed app's local slice/export
function with the same checked profiles, not its Send/Print function.

Confirm the artifact was created by this run and is nonempty. Check preview,
part count, orientation, supports and slicer warnings before handoff. Report the
absolute path, profile, time estimate and filament usage from the fresh slice.
Do not hand over an incomplete or stale file or estimate. **Not sent.**
