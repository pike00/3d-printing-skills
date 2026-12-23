# Onshape and FeatureScript

Use the [FeatureScript documentation](https://cad.onshape.com/FsDoc/) and, if
approved and available, Onshape Labs FeatureScript MCP for interactive authoring.
Use authorized Onshape REST exports from an immutable version for releases.
Never assume an account, document, element, feature, or OAuth configuration is
available. Confirm the target document, workspace, element and effect, and get
explicit approval before a cloud mutation. Isolate experimentation from a
released workspace. Never delete Onshape data through this workflow.

1. Measure intended dimensions and assembly clearances. Preserve existing CAD
   and exports as authoritative during a proof of concept.
2. Save the `.fs` locally before or alongside approved cloud writes. Compile,
   regenerate and inspect feature notices and real solid geometry. Verify any
   parameter variants that matter.
3. Create a named immutable version only after the authoring checks pass.
   Record document, version and element identifiers in local or appropriately
   private project configuration. Do not include real cloud IDs or tokens in
   distributed templates. Capture a source snapshot and the export settings.
4. Export STEP and STL from the immutable version. Verify source parity,
   body count, expected dimensions, orientation and watertightness. If an
   approved release export path is unavailable, report the blocker rather than
   calling a mutable workspace download reproducible.
5. Promote a proof-of-concept source only with measured parity and user
   approval. Publishing follows [repo-housekeeping](../../repo-housekeeping/SKILL.md).
