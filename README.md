# 3D Printing Skills

Four agent skills for designing, preparing, and maintaining 3D-printable parts. The collection contains instructions, templates, and local utilities, not printable devices or machine configurations.

| Skill | Use it for |
|---|---|
| [`create-model`](skills/create-model/SKILL.md) | SolidCraft authoring, imported models, fastener features, and studio renders |
| [`prepare-3d-model`](skills/prepare-3d-model/SKILL.md) | Mesh inspection, repair, conversion, orientation, and photogrammetry |
| [`print-prep`](skills/print-prep/SKILL.md) | Print settings, files-only slicing, desktop OrcaSlicer, and optional read-only Bambuddy inventory |
| [`repo-housekeeping`](skills/repo-housekeeping/SKILL.md) | Authorized publication, tags, and pinned submodule updates |

## Use the collection

Load the four folders from `skills/` together in a skill-enabled agent. If the
agent discovers project skills under `.agents/skills`, copy the four folders
there as siblings. Review conflicts before replacing any existing skill. For
commands that use `SKILL_DIR`, set it to the absolute directory containing the
invoked skill's `SKILL.md`.

SolidCraft is the authoring path for new CAD designs. Existing devices keep
their original source and build recipes; the former authoring guides are in
Git history. The slicing workflow uses OrcaSlicer with your own trusted
printer, process, and filament presets. The optional Bambuddy reader needs an
HTTPS URL and a read-status key from the environment. It does not control the
printer.

**Files only:** the printing workflow never sends a job to a printer. A
completed model, job brief, slice, or Git release is not authorization to print.

Run the offline inventory and brief regression tests with:

```sh
uv run --with pytest --with pyyaml pytest -q tests/
```
