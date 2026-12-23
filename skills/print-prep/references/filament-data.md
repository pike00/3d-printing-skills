# Filament notes

These are conditional starting points, not presets. Print with a profile for the
exact material, and record observations separately from vendor settings.

- **PLA:** use the manufacturer profile as a baseline. For thin or small parts
  look at cooling, first-layer contact and minimum layer time before changing
  speed. Check operating temperature before using it for a functional part.
- **Silk PLA:** gloss changes with speed and temperature, and seams/overhangs
  behave differently. Treat its settings as distinct from matte PLA; avoid
  ironing until it has been tested on that filament.
- **PETG:** check dryness, temperature, build plate compatibility, bridging and
  stringing. Do not assume a high-flow preset applies to a standard spool.
- **TPU and filled compounds:** follow the printer/nozzle/feed-system limits.
  Flexible filament may not be supported in a multi-spool feeder, and abrasive
  fillers need compatible nozzles and feed paths.
- **Engineering filaments:** verify enclosure, ventilation, nozzle, plate and
  drying requirements against the vendor and printer documentation.

Use [FDM settings](x1c-settings.md) for interactions. Background inspiration:
[adilkalam/orca](https://github.com/adilkalam/orca/tree/main/skills/print-prep).
