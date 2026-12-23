# Printing suggestions

## Build

```
just build     # -> export/<slug>.stl
just preview   # -> images/preview.png (inspection)
just render    # -> images/render-hero.png + render-top.png
```

Name the device's canonical source and where to change its parameters. List
only the build and inspection commands this device actually provides; regenerate
the exports and the studio render when the design changes.

## Print settings

- **Material:** PLA
- **Layer height:** 0.2 mm
- **Infill:** 15%
- **Walls:** 3 perimeters
- **Supports:** none
- **Orientation:** as exported
