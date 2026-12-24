# Orient and prepare geometry

For mesh checks without slicing, use [inspection](convert-inspect.md) and
[repair](repair.md). Choosing settings or generating toolpaths belongs to
[print-prep](../../print-prep/SKILL.md).

## Auto-orientation — Tweaker-3

If the operator has already approved and installed Tweaker-3, set
`TWEAKER_SCRIPT` to that absolute path and `GEOMETRY_PYTHON` to its existing
approved interpreter. Do not run a copy from a model download or clone a
repository to satisfy an orientation request. Otherwise choose a print face in
the user's existing geometry or slicer tool.

```sh
"$GEOMETRY_PYTHON" "$TWEAKER_SCRIPT" -i "$input" -o "$new_output" -x
```

Inspect the rotated STL, bed contact and load direction yourself; a heuristic
orientation score does not establish a good structural print face.

## Mesh booleans

Use the [manifold3d recipe](repair.md#manifold3d--the-modern-repaircsg-kernel) for
existing closed meshes. To change the design at the source, use
[create-model](../../create-model/SKILL.md).
