# build123d CAD

Use build123d for verified solid geometry, exact STEP exchange, or parameterized
parts authored in Python. Select dimensions and tolerances before building and
verify them against the B-rep, not against the input constants.

## Scaffold

The [build123d template](build123d/README.md) provides a part, an export/verification
harness, and pinned dependencies. From a shell with `SKILL_DIR` set to the
`create-model` skill directory, use a new local device directory:

```bash
template="$SKILL_DIR/references/build123d"
mkdir -p "$device/src" "$device/cad_kit"
cp "$template"/{spec.py,harness.py,__init__.py} "$device/cad_kit/"
cp "$template/part.py" "$device/src/part.py"
cp "$template"/{pyproject.toml,uv.lock,.gitattributes,.gitignore,.python-version} "$device/"
cp "$template/justfile.just" "$device/justfile"
```

`src/part.py` exposes `build() -> Part`. Use `expect` to assert actual solid
measurements, `expect_circle` for bores, and `add` for additional solids. Use
`just verify` for validity and dimensions, `just all` for STEP/STL/SVG and
verification, and `just report` for a dimension summary. A build that produces
geometry but fails to verify is not ready. Use the STEP for CAD handoff and the
STL for slicing. Keep the code and any non-default configuration needed to
reproduce the exports.
