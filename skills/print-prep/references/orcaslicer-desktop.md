# Desktop OrcaSlicer MCP

Use this route only for an open desktop project. Install and activate the
compatible [OrcaSlicer MCP connector](https://github.com/MaxEllis/orcaslicer-mcp)
or a compatible native backend, preserving local binding and script/connection
protections. Start with the read-only `get_status`: inspect backend, project,
active presets and unsaved changes. An MCP server running does not mean the
application is connected.

The stock OrcaSlicer 2.5 plugin requires **Prepare** to be open. It can inspect
presets, settings and a slice the user made, but cannot initiate slicing, move
models, or manage project files. Check the backend instead of assuming features.
Use `get_config` and `get_slice_status`; stale results are not current estimates.

Only change settings on request. Check temperature, speed, or flow changes
with `check_profile_physics` when supported; stop on a blocked result. Preserve
independent user edits and do not save without permission. Do not change scripts,
custom G-code, or printer connections, upload or dispatch. Use
[Bambuddy](bambuddy-inventory.md), not Orca project state, for live tray inventory.
