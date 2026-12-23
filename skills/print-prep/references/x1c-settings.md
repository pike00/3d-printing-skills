# FDM settings and troubleshooting

Start from the supported preset for the actual machine, nozzle diameter, build
plate and filament. Recommendations are not applied changes. Explain why a
setting matters and distinguish observed data from a starting point. Do not
copy flow dynamics, flow ratio or maximum volumetric speed between spools
without calibration. Use manufacturer ranges and heed material compatibility.

| Symptom or goal | Check first |
|---|---|
| Faster walls or thicker layers | Actual extrusion speed is bounded by `max_volumetric_flow / (layer_height * line_width)`. Raising requested speed may do nothing; changing layer height can raise demand. |
| Tiny layers unexpectedly slow | Inspect cooling and minimum layer time. Do not turn cooling protections off globally. |
| Infill ghosts through glossy walls | Look at overlap, wall order and geometry; preserve bonding for loaded parts. |
| Cantilevers or floating layers | Rotate or redesign first; inspect supports in a fresh slice. Do not assume unsupported islands will print. |
| Ironing a flat display face | Consider top or topmost only. Avoid ironing on fins and many separate peaks; it can extend the print unexpectedly. |
| Structural durability | Check layer direction, walls, material, intended load and actual conditions. Slicer estimates do not verify strength. |

For settings/questions use the existing printer profile; only generate a fresh
slice on request using [the explicit files-only workflow](x1c-slice.md). The
[filament notes](filament-data.md) explain the practical differences between
materials. Confirm behavior with the user's own spool and preset.
