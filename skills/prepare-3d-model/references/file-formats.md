# 3D printing file formats: what to keep and use

Choose by what the next person or tool needs to do. A design source, a mesh, an
editable slicer project, and a sliced job are different artifacts. Check import
and export support in the destination app; this is not a list of everything
SolidCraft or a given slicer can open.

| Format | Main use | What to watch for |
|---|---|---|
| SolidCraft `.build.json` | Rebuild a script-authored design and version the actual design choices in Git | The authoritative source for a script-backed part. Repeat changes in this source; edits to generated outputs are not picked up by a rebuild. |
| SolidCraft `.sc` | Open and edit the native CAD document with its feature timeline and parameters | The design source for UI-authored work; an editable but regenerable output for script-authored work. Not the same as OpenSCAD `.scad`. |
| SolidCraft `.design.json` | Inspect or compare a generated design snapshot in Git | A build output in the standard SolidCraft workflow, not a second design source. |
| `.step` / `.stp` | Hand precise solid or surface geometry to another CAD app or a machinist | Preferred neutral CAD exchange. Keeps geometry without the native timeline, sketches, or constraints. |
| Parasolid `.x_t` / `.x_b`; IGES `.igs` / `.iges` | Exchange geometry with a tool that specifically asks for it | Use STEP by default. Check Parasolid support; with IGES, verify that surfaces joined into the intended solid. |
| Native CAD or source: `.f3d`, `.FCStd`, `.scad`, CAD `.py`, FeatureScript `.fs` | Maintain an original Fusion, FreeCAD, OpenSCAD, Python CAD, or Onshape design | Keep the original for existing work. Re-exporting a mesh or STEP does not recover the author's feature history. |
| `.stl` | Send plain triangle geometry to a slicer; share a simple single-material part | No units, materials, color, or plate setup. Export in millimetres for the usual slicer workflow and confirm physical size. |
| `.3mf` model or editable slicer project | Keep multiple objects, explicit units, color/material data, or a reusable arranged plate | A geometry 3MF is not necessarily a slicer project. Paint, supports, presets, and plate data depend on the app and extensions. Verify that those survive in the target slicer. |
| `.gcode` / `.gcode.3mf` | Run or hand off an already-sliced job for the specific printer setup | Baked toolpaths, not editable CAD or a reusable plate project. Match the printer, nozzle, material, and plate. Regenerate from trusted inputs; don't print a downloaded job blindly. |
| `.glb` / `.gltf` | Share a textured or colored preview in a web viewer or renderer | GLB can bundle geometry and textures in one file; glTF may need companion files. Useful for viewing, not a substitute for manufacturing geometry. |
| `.obj` with `.mtl` and textures; `.ply` | Move scan meshes, surface appearance, or point clouds between tools | Keep OBJ companion assets. PLY may be points rather than closed geometry. Check units, watertightness, and surface fidelity before printing. |
| `.blend`, `.fbx`, `.usd` / `.usdz` | Keep scene, material, or animation data for rendering or interchange | Export only the intended geometry for printing; a scene can contain cameras, lights, and non-printable objects. |
| `.dxf` / `.svg`; `.pdf`, `.png` / `.jpg` | Exchange 2D profiles, dimension drawings, print templates, photos, or renders | Verify units and scale on profiles or paper templates. An image or drawing does not replace the 3D model. |

## Recommended SolidCraft workflow

1. **Design:** Keep one source of truth. In a Git-backed SolidCraft build, use
   `.build.json` as the source and regenerate the `.sc` and `.design.json`.
   If designing directly in the app without a build script, keep the `.sc` instead.
2. **Print:** Export one correctly oriented STL per printable body for routine
   single-material jobs. Use an editable `.3mf` when plate layout, multiple
   materials, painted colors, or slicer settings are worth reopening later.
3. **Exchange:** Export STEP when someone needs to measure or edit the geometry
   in another CAD system. Use GLB only when a viewer or rendering workflow needs it.
4. **Slice last:** Generate G-code only for the intended printer and settings.
   Treat it as a disposable job output, not a backup of the model. Do not run
   embedded post-processing from an untrusted slicer project.

For actual tool selection and round-trip checks, see [conversion](conversion.md).
