"""Security boundaries exercised without requiring a desktop application."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/create-model/scripts/render-solidcraft.py"
SPEC = importlib.util.spec_from_file_location("render_solidcraft", SCRIPT)
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)


class PresetResponses:
    def __init__(self, **consent):
        self.consent = consent
        self.changes = []

    def cmd(self, command, params):
        if command == "render.preset.resolve":
            return {"revision": 7, **self.consent}
        self.changes.append((command, params))


@pytest.mark.parametrize(
    ("preset", "consent", "view", "effect"),
    [
        ("studio", {"requires_lighting_consent": True}, {"replace_lighting_and_environment": True}, "lighting"),
        ("studio", {"requires_stage_consent": True}, {}, "stage"),
        (None, {}, {"stage": False}, "stage"),
        (None, {}, {"ground_margin": 1}, "stage"),
    ],
)
def test_scene_replacement_in_config_or_preset_cannot_approve_it(preset, consent, view, effect):
    client = PresetResponses(**consent)
    with pytest.raises(renderer.SolidCraftError, match=effect):
        renderer.apply_studio_preset(client, "hero", preset, {}, view, False)
    assert client.changes == []


def test_default_view_does_not_request_a_preset_or_change_the_stage():
    class ExistingScene:
        def cmd(self, command, params):
            pytest.fail(f"default view touched scene settings: {command}")

    renderer.apply_studio_preset(ExistingScene(), "hero", None, {}, {}, False)


def test_approved_scene_replacement_applies_only_the_requested_changes():
    client = PresetResponses(requires_lighting_consent=True)
    renderer.apply_studio_preset(client, "hero", "studio", {}, {"stage": False}, True)
    assert client.changes == [
        ("render.preset.apply", {
            "id": "studio", "name": "hero", "expected_revision": 7,
            "replace_lighting_and_environment": True, "replace_stage": False, "set": {},
        }),
        ("render.stage.clear", {"name": "hero"}),
    ]


@pytest.fixture
def device(tmp_path):
    path = tmp_path / "part"
    (path / "src").mkdir(parents=True)
    (path / "export").mkdir()
    (path / "export/part.stl").write_bytes(b"selected mesh data")
    return path


def run_cli(monkeypatch, device, config, *args):
    (device / "src/render.json").write_text(json.dumps(config))
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), str(device), *args])
    return renderer.main()


@pytest.mark.parametrize("field", ["config", "mesh", "design", "output", "images"])
def test_cli_refuses_paths_outside_the_device_before_launch(monkeypatch, device, capsys, field):
    outside = device.parent / "outside"
    outside.mkdir()
    (outside / "render.json").write_text("{}")
    (outside / "part.stl").write_bytes(b"not selected")
    (outside / "design.sc").write_bytes(b"not selected")
    config = {"parts": [{"stl": "export/part.stl"}]}
    args = []
    if field == "config":
        args = ["--config", str(outside / "render.json")]
    elif field == "mesh":
        (device / "export/link.stl").symlink_to(outside / "part.stl")
        config["parts"][0]["stl"] = "export/link.stl"
    elif field == "design":
        (device / "src/design.sc").symlink_to(outside / "design.sc")
        config = {"design": "src/design.sc"}
    elif field == "output":
        config["views"] = {"hero": {"output": "../../outside/part.png"}}
    else:
        (device / "images").symlink_to(outside, target_is_directory=True)

    monkeypatch.setattr(renderer, "McpClient", lambda _: pytest.fail("launched before path validation"))
    assert run_cli(monkeypatch, device, config, *args) == 1
    assert "render:" in capsys.readouterr().err
    assert not list(outside.glob("*.png"))


def test_source_and_existing_output_are_preserved_without_separate_approval(monkeypatch, device):
    images = device / "images"
    images.mkdir()
    old_output = images / "render-hero.png"
    old_output.write_bytes(b"previous render")
    (device / "src/unrelated.txt").write_text("not a render input")
    config = {"parts": [{"stl": "export/part.stl"}], "views": {"hero": {}}}
    scratch = set()

    class RenderSession:
        def __init__(self, workspace):
            assert workspace.parent == images
            assert set(p.relative_to(workspace).as_posix() for p in workspace.rglob("*") if p.is_file()) == {
                "inputs/export/part.stl"
            }
            scratch.add(workspace)

        def cmd(self, name, args):
            return {"backends": []}

        def close(self):
            pass

    def temporary_render(client, inputs, config, name, view, job, output, *, allow_scene_replacement):
        assert (inputs / "export/part.stl").read_bytes() == b"selected mesh data"
        assert old_output.read_bytes() == b"previous render"
        assert not allow_scene_replacement  # output approval is not scene approval
        output.write_bytes(b"rendered image")

    monkeypatch.setattr(renderer, "McpClient", RenderSession)
    monkeypatch.setattr(renderer, "render_view", temporary_render)
    assert run_cli(monkeypatch, device, config) == 1
    assert old_output.read_bytes() == b"previous render" and not scratch
    assert run_cli(monkeypatch, device, config, "--overwrite-output") == 0
    assert old_output.read_bytes() == b"rendered image"
    assert (device / "export/part.stl").read_bytes() == b"selected mesh data"
    assert scratch and all(not path.exists() for path in scratch)
