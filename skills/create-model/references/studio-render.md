# SolidCraft studio rendering

Render a trusted STL assembly or self-contained native design with the
[local render helper](../scripts/render-solidcraft.py) and an existing,
operator-approved SolidCraft CLI. If necessary, the operator can set
`SOLIDCRAFT_CLI` to the approved executable. Do not install or reconfigure the
tool. Prepare a local `src/render.json` from the [example](render.json).
Keep the config and input files inside the device directory. The helper
copies only the selected geometry into a temporary workspace and limits
the headless MCP process's file access to that workspace. Do not load
untrusted render configurations or broaden MCP access to resolve missing assets.

```sh
uv run --offline --script "$SKILL_DIR/scripts/render-solidcraft.py" "$device"
```

If using one of the `justfile` templates, set `CREATE_MODEL_SKILL_DIR` to the
same directory first, then run `just render` from the device.

Use `--only hero` for one view. For native geometry use `design` and an optional
`colors` body-name map instead of the `parts` list. An STL part can have
`color`, `center_xy`, `place_on` and `translate`. The config's `views` keys set
output PNG names and can override `yaw_deg`, `pitch_deg`, exposure, preset,
resolution and framing. For detail or assembly views use `camera`, `show`,
view-specific `translate`, or `flip_x`. The default preserves scene settings;
it does not load a studio preset. An optional `preset` such as
`NATIVE-STUDIO-023` may request replacing lighting, environment, or stage.
Those replacements and the `stage: false` and `ground_margin` options
require separate approval. Name the change before obtaining approval; pass
`--allow-scene-replacement` only after that approval. Do not retry a consent
refusal with the flag on your own.

Images go under the device's `images/` directory; output names must be PNG
basenames. Existing images are not replaced unless the user authorizes it
and `--overwrite-output` is passed. No source design is saved or edited. Check
the actual images; a realistic render is not a geometry validation.

Only change the requested render inputs and outputs. Do not scaffold, publish,
or slice as an implicit part of a render request.
