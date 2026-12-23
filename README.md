# 3D Printing Skills

Four agent skills for designing, preparing, and maintaining 3D-printable parts. The collection contains instructions, templates, and local utilities, not printable devices or machine configurations.

| Skill | Use it for |
|---|---|
| [`create-model`](skills/create-model/SKILL.md) | Parametric CAD, imported models, fastener features, and studio renders |
| [`prepare-3d-model`](skills/prepare-3d-model/SKILL.md) | Mesh inspection, repair, conversion, orientation, and photogrammetry |
| [`print-prep`](skills/print-prep/SKILL.md) | Print settings, files-only slicing, desktop OrcaSlicer, and optional read-only Bambuddy inventory |
| [`repo-housekeeping`](skills/repo-housekeeping/SKILL.md) | Authorized publication, tags, and pinned submodule updates |

## Use the collection

Load the four folders from `skills/` together in a skill-enabled agent. If the
agent discovers project skills under `.agents/skills`, copy the four folders
there as siblings. Review conflicts before replacing any existing skill. For
commands that use `SKILL_DIR`, set it to the absolute directory containing the
invoked skill's `SKILL.md`.

CAD apps, slicers, and MCP servers are optional and are selected per task. Use
your own trusted printer, process and filament presets. The Bambuddy reader
requires a separately configured HTTPS URL and a read-status key supplied
through the environment. It does not configure or control the printer.

**Files only:** the printing workflow never sends a job to a printer. A
completed model, job brief, slice, or Git release is not authorization to print.

Run the offline inventory and brief regression tests with:

```sh
uv run --with pytest --with pyyaml pytest -q tests/
```
