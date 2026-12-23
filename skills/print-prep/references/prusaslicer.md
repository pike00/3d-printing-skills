# PrusaSlicer — explicitly selected non-X1C jobs

Use only when the user asks to slice with an identified non-X1C machine and its
verified PrusaSlicer configuration. Use [the X1C route](x1c-slice.md) for the
Bambu X1C. Ask for the exact profile if unavailable; do not fall back to the
app's default machine or filament.

Export the trusted config from PrusaSlicer, check that the effective profile has
no untrusted post-processing scripts, and use a fresh output path:

```sh
prusa-slicer --export-gcode model.stl --load config.ini --output out.gcode
```

On macOS the Homebrew cask's executable is
`/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer`. If only geometry
inspection is needed, use [prepare-3d-model](../../prepare-3d-model/SKILL.md).
Check the new output and report its slice estimates and any warnings. Deliver
files only; never send them to the printer.
