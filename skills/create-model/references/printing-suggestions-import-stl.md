# Printing suggestions

## Source mesh

`export/<slug>.stl` is the **source of truth**. There is no parametric rebuild step in this repo.

```
just preview         # -> images/preview.png (requires f3d; optional inspection)
just render          # -> images/render-hero.png + render-top.png
```

Replace the STL in `export/` if you obtain a revised mesh from the original source, then re-run `just render`.

## Print settings

- **Material:** PLA
- **Layer height:** 0.2 mm
- **Infill:** 15%
- **Walls:** 3 perimeters
- **Supports:** as needed for overhangs
- **Orientation:** as exported (verify in slicer)
