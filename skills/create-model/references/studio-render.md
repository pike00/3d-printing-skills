# SolidCraft studio rendering

Render an existing STL assembly or native design snapshot with SolidCraft. The
bundled [render helper](../scripts/render-solidcraft.py) uses the installed CLI
locally. Set `SOLIDCRAFT_CLI` if it is not discoverable. Prepare a trusted
`src/render.json` from the [example](render.json) using paths relative to the
part's directory. Do not load source files outside the intended workspace.

```sh
uv run --script "$SKILL_DIR/scripts/render-solidcraft.py" "$device"
```

If using one of the `justfile` templates, set `CREATE_MODEL_SKILL_DIR` to the
same directory first, then run `just render` from the device.

Use `--only hero` for one view. For native geometry use `design` and an optional
`colors` body-name map instead of the `parts` list. An STL part can have
`color`, `center_xy`, `place_on` and `translate`. The config's `views` keys set
output names and can override `yaw_deg`, `pitch_deg`, exposure, preset,
resolution and framing. For detail or assembly views use `camera`, `show`,
view-specific `translate`, `flip_x`, or `stage: false` as applicable. Output
images are written under the device's `images/` directory. Check the actual
images; a realistic render is not a geometry validation.

Only change the requested render inputs and outputs. Do not scaffold, publish,
or slice as an implicit part of a render request.
