# SolidCraft authoring

SolidCraft is the supported authoring path for new CAD. For a script-backed
part, `src/<slug>.build.json` is the canonical source. `just build` generates:

- `src/<slug>.design.json` — Git-diffable design snapshot.
- `src/<slug>.sc` — editable SolidCraft document with feature timeline.
- `export/*.stl` — print-ready part exports (plus assembly where applicable).

For a model authored directly in the app without a build script, keep the
native `.sc` as source instead. Do not maintain both as independent sources.

## Build and inspect

```just
slug := "<slug>"

build *PARAMS:
    solidcraft-cli run src/{{slug}}.build.json --script-relative --save src/{{slug}}.design.json {{PARAMS}}
    solidcraft-cli run src/{{slug}}.design.json --quiet --save src/{{slug}}.sc
```

- Override named parameters with `just build rod_d="26 mm" bin_scale=1`
  (`--param NAME=EXPR` also works on CLI evaluation and snapshots).
- Close an open `.sc` before rebuilding over it. Otherwise the app can keep
  showing the previous design. Open the rebuilt file with
  `open -a SolidCraft src/<slug>.sc` and inspect its timeline and parameters.
- `solidcraft-cli eval src/<slug>.design.json` reports bounding boxes, volumes,
  and mass. Use `file.export` in the script; record `body.print_face` for each
  printable body and use `lay_on_print_faces: true` for per-part STLs.
- For source control reviews, compare the build script and generated design
  JSON. Review the editable `.sc` in SolidCraft rather than installing a Git
  text conversion driver. Ignore `*.sc.bak` and `~.*.sc.lock`.

## Model conventions

1. Define named parameters up front with units, purpose and valid ranges.
   Derive dimensions instead of scattering constants through feature values.
2. Use `parameters.favorite` for the parameters the user actually adjusts.
3. Use `config.configure` and `config.row` for named variants. Declare meaningful
   `parameter_range` rules with `config.rule`. Add rows in order or rename the
   `Default` row; `config.row` cannot set an index that does not exist. Rules
   apply on row/configuration activation, not to every arbitrary expression.
4. Use `document.metadata.set` for project, description, material, license,
   revision, part number and a project-owned design-facts namespace. Record hardware, what the
   part mounts to, measured dimensions and print faces in the design, and mirror
   the facts and parameter/configuration tables in the device README.
5. Pattern counts must be whole numbers: derive one rounded value and reuse it
   for both the count and its geometry. Expressions support basic arithmetic,
   trigonometry, `sqrt`, `abs`, `min`, `max`, `floor`, `ceil`, `round`, `mod`,
   `exp`, `ln`, `log`, `pow`, `sign`, `hypot`, `pi`, and units, not comparisons
   or `if`.

## Verify

- **Read all diagnostics.** For script-backed designs, run `just build` and
  read CLI stderr and command results (`--results` for a direct script run),
  or read the MCP replies, including import and export warnings. A successful
  command or plausible render does not clear diagnostics.
- Inspect the existing design before editing and the full timeline at the end
  of each checked rebuild. Use
  `inspect_design {"measure":false,"sketches":false,"timeline":"summary"}` and
  read every page for feature warnings/errors, parameter errors and failed
  sketch solves. For CLI builds, inspect the rebuilt file in the app or via
  `solidcraft-cli mcp --headless --in src/<slug>.sc`.
- **Fix the first upstream cause**, whether it is a parameter, constraint,
  pick or geometry error. Do not suppress a feature, roll back history, disable
  validation, or pass `--allow-errors` to hide a diagnostic. If Combine Join
  reports disconnected pieces, verify the picks and overlap and measure one
  connected solid, or keep intentionally separate pieces as named bodies.
- Measure the intended bodies, bounds, holes and exported STL dimensions.
  Build at least one non-default configuration, restore the intended delivery
  settings, and inspect the final design again.
- **Completion gate: zero warnings and zero errors.** Report the counts and
  configurations checked. If anything remains or a full check could not run,
  report the affected feature or step and why delivery is blocked.
- For hero images use the separate [studio render](studio-render.md) procedure.
