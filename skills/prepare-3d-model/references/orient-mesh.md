# Orient and prepare geometry

For mesh checks without slicing, use [inspection](convert-inspect.md) and
[repair](repair.md). Choosing settings or generating toolpaths belongs to
[print-prep](../../print-prep/SKILL.md).

## Auto-orientation — Tweaker-3

Review the upstream tool before running it from a user-selected tools directory:

```sh
git clone https://github.com/ChristophSchranz/Tweaker-3 "$tools/Tweaker-3"
uv run "$tools/Tweaker-3/Tweaker.py" -i model.stl -o oriented.stl -x
```

Inspect the rotated STL, bed contact and load direction yourself; a heuristic
orientation score does not establish a good structural print face.

## Mesh booleans

Use the [manifold3d recipe](repair.md#manifold3d--the-modern-repaircsg-kernel) for
existing closed meshes. To change the design at the source, use
[create-model](../../create-model/SKILL.md).
