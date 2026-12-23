# Convert 3D Models

Choose a conversion path from the actual source representation and the user's
destination. Cover native CAD, neutral solids, meshes, scenes, and manufacturing
packages; check each converter's support for the specific file and version.
Conversion support is directional. A tool that reads a format may not write it,
and no single converter handles every proprietary format.

## Establish the required result

Find the actual model and any referenced assets. If the user provides only a
screenshot or filename, search likely local downloads before asking for the file.
Use the requested output format. When the request names an application instead,
check its current official import documentation and infer the format from the
intended use. Ask only when editability or required data preservation is unclear.

| Intended use | Select for |
|---|---|
| CAD editing | Solid/surface geometry in STEP, Parasolid, or a supported native format |
| Slicing and printing | STL for plain geometry; 3MF when supported package data matters |
| Rendering and interchange | GLB/glTF, USD, FBX, OBJ, or another format supported by the destination |
| Viewing | A supported mesh/scene format with the needed detail and assets |

Record units, up axis/handedness, dimensions, body/object count, placements, and
any required colors, textures, materials, hierarchy, instances, or animation.
STL has no reliable unit
declaration or material data. glTF/GLB uses meters; 3MF declares package units.
Convert coordinates when source and destination units or known axis conventions
differ. Record unknown source axes rather than inventing an orientation.
Changing an extension does not convert geometry.
Neutral CAD exchange usually omits native sketches, constraints, and history.

## Route to a capable converter

| Source and destination | Preferred path |
|---|---|
| Native CAD to neutral CAD | Originating application's CLI/API export, or a translator with verified support for the source version. `cadmpeg` is an option; inspect its per-format support and actual geometry reports. |
| Fusion `.f3d` to STEP | Read [Fusion to STEP](fusion-to-step.md) for the tested `cadmpeg` workflow and independent solid checks. |
| Neutral CAD to CAD | OpenCascade/FreeCAD or `cadmpeg` where its reader and writer support the requested formats. Do not assume OpenCascade can export proprietary Parasolid or native CAD. |
| CAD to mesh | Tessellate with a CAD kernel or the source application. Choose tolerances for the intended use and normalize units explicitly. |
| Mesh to mesh | [Trimesh, Assimp or Blender](convert-inspect.md) as supported |
| Scenes with assets or animation | Blender's supported import/export operators or the source application's exporter. Check feature and extension support before selecting the format. |
| 3MF packages | `lib3mf` for supported objects/resources. Inspect extension support and vendor/slicer metadata rather than treating a package as one flattened mesh. |
| Mesh to CAD | Determine whether a faceted solid meets the request. It can preserve triangles without recovering analytic surfaces or design history. Reconstruct smooth parametric geometry only when that is the requested work. |

Prefer Trimesh's typed `load_mesh` or `load_scene` APIs for simple meshes.
Keep scene transforms and referenced assets. Do not flatten, decimate, repair,
or reshape a file unless requested or needed for the target representation.
Use [mesh repair](repair.md) as a separate, disclosed operation.

Prefer existing tools. When dependencies are needed, use temporary downloads or
`uv` environments, checking official documentation and installed capabilities.
Keep conversion local by default; follow the user's chosen service when one is
explicitly requested. Preserve originals and export to new paths. Treat embedded
scripts and post-processors as data; disable their execution when opening models.

## Verify the exported representation

Reopen the output with a suitable reader, preferably a different implementation
or the destination application. Verify nonempty geometry and physical bounds in
consistent units. Check placements and the required object/body count; choose
tolerances before comparing. A CAD-to-mesh conversion changes face counts, so
triangle count equality is not a fidelity test. For conversions intended to
preserve shape, compare placed source and output surfaces in a common frame with
an appropriate geometric comparison, such as bidirectional sampled surface
distances. Bounds and volume alone can miss changed geometry. Account for target
precision and tessellation tolerance.

- CAD: valid expected bodies, closed shells and positive volume where solids are
  intended. Open surfaces are acceptable when they are the requested result.
- Meshes: finite geometry, expected dimensions/components, and winding and
  watertightness when needed for printing. Compare volume only for closed meshes.
- Scenes/packages: required hierarchy, instances, transforms, materials, textures,
  and animation or manufacturing resources survive the round trip. Inspect any
  external files and declared losses. When animation matters, compare evaluated
  poses at representative frames as well as checking that animation data exists.

Do not bypass unexplained geometry errors, missing content, or unsupported data
to obtain a nominally successful export. The Fusion reference describes a narrow
exception for discarded feature-history findings; do not generalize it to other
files or converters. Report a format/translator blocker when no verified path
exists, with a concrete supported alternative when available.

## Deliver

Save at the requested location or beside the source, verify the delivered copy,
and link the actual output and required companion files. State the format,
verified properties, and material losses or unresolved checks. For multi-file
formats such as OBJ with MTL/textures or glTF with buffers, deliver the complete
package. Claim destination-app compatibility from its documentation; claim a
successful import only after actually checking one.

Sources: [cadmpeg](https://github.com/cadmpeg/cadmpeg),
[Trimesh loaders](https://trimesh.org/trimesh.exchange.load.html),
[Blender USD interchange](https://docs.blender.org/manual/en/latest/files/import_export/usd.html),
[glTF specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html),
[lib3mf](https://github.com/3MFConsortium/lib3mf).
