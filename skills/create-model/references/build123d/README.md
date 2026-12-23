# build123d device template

Use the [scaffold instructions](../build123d-cad.md) to place these files in a
new workspace. Keep `src/part.py` as the authoritative model and `cad_kit/` as
its small build, export and verification harness. Install [uv](https://docs.astral.sh/uv/)
and [just](https://just.systems/); the included lock describes dependencies.

1. Put tunable dimensions and units in `src/part.py`. Build deliberately named
   solids and assert meaningful dimensions with `Part.expect` or `Part.expect_circle`.
2. Run `just verify`, then `just all` to export STEP/STL/SVG and verify. Inspect
   the generated artifact bounds and orientation. Report warnings or failed
   assertions rather than accepting a partially verified build.
3. Use `just report` for a summary. `just render` uses the installed display or
   an appropriate headless graphics environment for an inspection image.

The template does not publish anything or send geometry or G-code to a printer.
