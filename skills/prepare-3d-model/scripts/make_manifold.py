"""LAST-RESORT mixed-defect manifold cleanup via Blender's 3D-Print Toolbox.

Run INSIDE Blender (headless), NOT via uv — bpy is Blender's embedded interpreter:

    blender --background --python make_manifold.py -- input.stl output.stl

Use only when the bundled repair helper and the PyMeshLab escalation fail to
close a mesh. Blender's
`Make Manifold` (print3d_clean_non_manifold) is the most aggressive fixer — it will
delete/patch geometry to force a closed manifold, so it can alter the sculpt. Prefer the
lighter tiers first.

Requires the Blender cask (`brew install --cask blender`) and enables the bundled
`object_print3d_utils` addon. STL import/export operator names differ across Blender
versions, so both the 4.x (`wm.stl_*`) and legacy (`*_mesh.stl`) spellings are attempted.

Security: operates only on the two argv paths passed after `--`; never runs embedded
mesh/slicer scripts. Treat the input as untrusted (see the skill's security notes).
"""
import sys

import bpy


def argv_after_ddash() -> list[str]:
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def clear_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def import_mesh(path: str) -> None:
    if hasattr(bpy.ops.wm, "stl_import"):          # Blender >= 4.0
        bpy.ops.wm.stl_import(filepath=path)
    else:                                           # legacy addon operator
        bpy.ops.import_mesh.stl(filepath=path)


def export_mesh(path: str) -> None:
    if hasattr(bpy.ops.wm, "stl_export"):
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True)
    else:
        bpy.ops.export_mesh.stl(filepath=path, use_selection=True)


def main() -> int:
    args = argv_after_ddash()
    if len(args) < 2:
        print("usage: blender -b --python make_manifold.py -- input.stl output.stl", file=sys.stderr)
        return 2
    src, dest = args[0], args[1]

    bpy.ops.preferences.addon_enable(module="object_print3d_utils")

    clear_scene()
    import_mesh(src)

    obj = bpy.context.selected_objects[0]
    bpy.context.view_layer.objects.active = obj

    # Basic cleanup, then the 3D-Print-Toolbox non-manifold fixer.
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles()
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Make Manifold: iteratively deletes/patches non-manifold geometry.
    bpy.ops.mesh.print3d_clean_non_manifold()

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    export_mesh(dest)
    print(f"-> wrote {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
