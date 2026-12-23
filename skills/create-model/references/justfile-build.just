openscad := env_var_or_default("OPENSCAD", "openscad")
src      := "src/<slug>.scad"

# export the print-ready STL
build:
    {{openscad}} -o export/<slug>.stl {{src}}

# inspection PNG (OpenSCAD flat preview — not the showcase image)
preview:
    xvfb-run -a {{openscad}} --imgsize=1200,900 --colorscheme=Tomorrow \
      --autocenter --viewall -o images/preview.png {{src}}

# SolidCraft studio render: render-hero.png + render-top.png
render *ARGS:
    uv run --script "${CREATE_MODEL_SKILL_DIR:?Set CREATE_MODEL_SKILL_DIR}/scripts/render-solidcraft.py" . {{ARGS}}

clean:
    rm -f export/*.stl
