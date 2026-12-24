# X1C inventory with Bambuddy

Use the current printer status from Bambuddy, if the user has it configured.
Saved tray maps, slicer presets, historical jobs, and other services are not
live inventory for this workflow. If Bambuddy is unavailable, do not invent
an empty AMS or assume a material match.

Set `BAMBUDDY_URL` to your trusted HTTPS service address. Supply a
`BAMBUDDY_API_KEY` from your approved secret store, scoped to **Read Status**
for the intended X1C. Do not put it in the repository, logs or command arguments.
The optional reader uses only `GET /api/v1/printers/` and
`GET /api/v1/printers/{id}/status`:

```sh
uv run --offline --script "$SKILL_DIR/scripts/ams_bambuddy.py"
uv run --offline --script "$SKILL_DIR/scripts/ams_bambuddy.py" --material "$material"
```

Use `--printer-id` if the service lists more than one active X1C. Use `--color`
with a known RGB code for exact matching. The script handles standard four-slot
AMS units and the X1C's external holder. It reports the printer ID and loaded
slots, and optionally an assessment. An offline, unconfigured, incomplete or
unidentified tray report is **unknown** and requires user confirmation. A complete
report that explicitly shows empty trays is different: a spool swap is needed.
Do not refresh, load, unload, heat, or otherwise control the printer via this
workflow. See the [Bambuddy API](https://wiki.bambuddy.cool/reference/api/).
