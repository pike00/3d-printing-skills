set positional-arguments

slug    := "<slug>"

# STL in export/ is the source of truth — no geometry build step.
preview:
    f3d export/{{slug}}.stl --output=images/preview.png --resolution=1200,900

# SolidCraft studio render: render-hero.png + render-top.png
render *ARGS:
    uv run --offline --script "${CREATE_MODEL_SKILL_DIR:?Set CREATE_MODEL_SKILL_DIR}/scripts/render-solidcraft.py" . "$@"
