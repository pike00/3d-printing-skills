# OpenSCAD

Use the existing `.scad` source or choose OpenSCAD for CSG-as-code. Set the
units and named parameters first. Use functions for values and modules for
geometry; prefer `use` for library definitions. Set `$fn`/`$fa`/`$fs` deliberately,
overlap unions and over-cut subtractions to avoid coincident zero-thickness
faces, and put mating clearance in an explicit parameter. Use
[BOSL2](https://github.com/BelfrySCAD/BOSL2) when it avoids duplicating primitives.
Keep its dependency reproducible with `OPENSCADPATH` or a pinned library.

Run with a known OpenSCAD binary, for example:

```sh
openscad -D 'size=40' -o export/part.stl src/part.scad
```

Use the [build recipe](justfile-build.just) if the user uses `just`. For an
assembly, keep shared parameters in the authoritative model and use thin export
modules for separate parts. `-D` overrides named parameters; `-d` can emit
Make-style dependencies. A preview is not proof of a successful solid export:
verify a new nonempty STL and its topology, units, dimensions and print face.
Re-export affected variants after source changes. Do not commit binary churn
when geometry has not changed. Use [studio rendering](studio-render.md) for
product images and OpenSCAD previews for geometric inspection.
