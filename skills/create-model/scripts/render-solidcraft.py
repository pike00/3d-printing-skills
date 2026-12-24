#!/usr/bin/env -S uv run --offline --script
# /// script
# requires-python = ">=3.12"
# ///
"""Photorealistic SolidCraft studio renders for local part files via MCP.

Drives SolidCraft's MCP server (`solidcraft-cli mcp --headless --render-gpu`)
over JSON-RPC: builds the scene from the device's `src/render.json`,
auto-frames each view, and exports PNGs into `images/`. Renders retain
the scene settings unless the operator chooses and approves replacements.

Usage:
    uv run --offline --script render-solidcraft.py <device-dir>
    uv run --offline --script render-solidcraft.py --only hero <device-dir>
    uv run --offline --script render-solidcraft.py --list <device-dir>
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

APP_CLI = "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"
SOLIDCRAFT_CLI = os.environ.get(
    "SOLIDCRAFT_CLI", APP_CLI if Path(APP_CLI).exists() else "solidcraft-cli"
)

DEFAULTS = {
    "yaw_deg": -45.0,
    "pitch_deg": 35.0,
    "margin": 1.12,
    "fov_deg": 0.0,
    "width": 1920,
    "height": 1080,
    "samples": 64,
    "denoise": True,
    "timeout": 600,
}


class SolidCraftError(RuntimeError):
    pass


class McpClient:
    """Minimal stdio JSON-RPC client for `solidcraft-cli mcp`."""

    def __init__(self, workspace: Path):
        args = [
            SOLIDCRAFT_CLI, "mcp", "--headless", "--render-gpu",
            "--require-allow-path", "--allow-path", str(workspace),
        ]
        self.proc = subprocess.Popen(
            args,
            cwd=workspace,
            env={key: value for key, value in os.environ.items() if not key.startswith("SOLIDCRAFT_MCP_")},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._id = 0
        try:
            self._rpc(
                "initialize",
                {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "render-solidcraft", "version": "1"},
                },
            )
            self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        except BaseException:
            self.close()
            raise

    def _send(self, msg: dict) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def _rpc(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        rid = self._id
        msg = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)
        assert self.proc.stdout is not None
        while True:
            line = self.proc.stdout.readline()
            if not line:
                err = self.proc.stderr.read() if self.proc.stderr else ""
                raise SolidCraftError(f"solidcraft MCP closed: {err.strip()}")
            try:
                reply = json.loads(line)
            except json.JSONDecodeError:
                continue
            if reply.get("id") != rid:
                continue
            if "error" in reply:
                raise SolidCraftError(json.dumps(reply["error"]))
            return reply["result"]

    def call(self, name: str, arguments: dict) -> object:
        result = self._rpc("tools/call", {"name": name, "arguments": arguments})
        texts = [
            c.get("text", "")
            for c in result.get("content", [])
            if c.get("type") == "text"
        ]
        data: object = None
        if texts:
            try:
                data = json.loads(texts[0])
            except json.JSONDecodeError:
                data = texts[0]
        if result.get("isError"):
            raise SolidCraftError(f"{name}: {data}")
        return data

    def cmd(self, command: str, params: dict | None = None) -> object:
        return self.call("call_command", {"id": command, "params": params or {}})

    def close(self) -> None:
        try:
            if self.proc.stdin:
                self.proc.stdin.close()
            self.proc.terminate()
            self.proc.wait(timeout=5)
        except Exception:
            self.proc.kill()


def bbox_of(bodies: list[dict]) -> tuple[list[float], list[float]]:
    mins = [min(b["bbox"]["min"][i] for b in bodies) for i in range(3)]
    maxs = [max(b["bbox"]["max"][i] for b in bodies) for i in range(3)]
    return mins, maxs


def camera_for(
    mins: list[float],
    maxs: list[float],
    aspect: float,
    yaw_deg: float,
    pitch_deg: float,
    margin: float,
    fov_deg: float = 0.0,
) -> dict:
    """Camera framing the bbox from yaw/pitch; orthographic unless fov_deg > 0."""
    center = [(mins[i] + maxs[i]) / 2.0 for i in range(3)]
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    forward = [
        math.sin(yaw) * math.cos(pitch),
        math.cos(yaw) * math.cos(pitch),
        -math.sin(pitch),
    ]
    right = [math.cos(yaw), -math.sin(yaw), 0.0]
    up = [
        right[1] * forward[2] - right[2] * forward[1],
        right[2] * forward[0] - right[0] * forward[2],
        right[0] * forward[1] - right[1] * forward[0],
    ]
    up_len = math.sqrt(sum(v * v for v in up)) or 1.0
    up = [v / up_len for v in up]
    half_h = half_w = 0.0
    for x in (mins[0], maxs[0]):
        for y in (mins[1], maxs[1]):
            for z in (mins[2], maxs[2]):
                v = [x - center[0], y - center[1], z - center[2]]
                half_h = max(half_h, abs(sum(v[i] * up[i] for i in range(3))))
                half_w = max(half_w, abs(sum(v[i] * right[i] for i in range(3))))
    if fov_deg > 0:
        half_tan = math.tan(math.radians(fov_deg) / 2.0)
        distance = max(half_h / half_tan, half_w / (half_tan * aspect)) * margin
    else:
        # Ortho visible height = 0.8 * distance, visible width = height * aspect.
        distance = max(half_h / 0.4, half_w / (0.4 * aspect)) * margin
    return {
        "target": center,
        "yaw": yaw,
        "pitch": pitch,
        "roll": 0.0,
        "up": "z",
        "distance": round(max(distance, 1.0), 3),
        "fov": math.radians(fov_deg),
    }


def measure_bodies(client: McpClient) -> list[dict]:
    data = client.call("measure", {"summary": False})
    return data["bodies"] if isinstance(data, dict) else data


def visible_bodies(client: McpClient) -> list[dict]:
    inspect = client.cmd("document.inspect", {})
    visible = {b["name"] for b in inspect.get("bodies", []) if b.get("visible", True)}
    return [b for b in measure_bodies(client) if b["name"] in visible]


def move_occurrence(client: McpClient, occurrence: int, delta: list[float]) -> None:
    if all(abs(v) < 1e-9 for v in delta):
        return
    params = {"occurrence": occurrence, "translate": delta, "space": "world"}
    try:
        client.cmd("occurrence.move", params)
    except SolidCraftError as exc:
        if "grounded" not in str(exc):
            raise
        client.cmd("occurrence.ground", {"occurrence": occurrence, "grounded": False})
        client.cmd("occurrence.move", params)


def rotate_occurrence(
    client: McpClient, occurrence: int, axis: list[float], angle: float, origin: list[float]
) -> None:
    params = {
        "occurrence": occurrence,
        "axis": axis,
        "angle": angle,
        "origin": origin,
        "space": "world",
    }
    try:
        client.cmd("occurrence.move", params)
    except SolidCraftError as exc:
        if "grounded" not in str(exc):
            raise
        client.cmd("occurrence.ground", {"occurrence": occurrence, "grounded": False})
        client.cmd("occurrence.move", params)


def apply_view_controls(
    client: McpClient,
    occurrences: dict[str, int],
    view: dict,
) -> None:
    for name, delta in view.get("translate", {}).items():
        occ = occurrences.get(name)
        if occ is not None:
            move_occurrence(client, occ, list(delta))
    if view.get("hide"):
        client.cmd("browser.visibility", {"items": view["hide"], "visible": False})
    if view.get("show"):
        client.cmd(
            "browser.visibility",
            {"items": view["show"], "visible": True, "isolate": True},
        )
    if view.get("flip_x"):
        lo, hi = bbox_of(visible_bodies(client))
        origin = [0.0, 0.0, (lo[2] + hi[2]) / 2.0]
        for occ in occurrences.values():
            rotate_occurrence(client, occ, [1.0, 0.0, 0.0], math.pi, origin)


def build_scene(
    client: McpClient,
    device: Path,
    config: dict,
    view: dict,
) -> None:
    """Create the scene for one view."""
    occurrences: dict[str, int] = {}

    if config.get("design"):
        client.call("open", {"path": str((device / config["design"]).resolve())})
        names = [b["name"] for b in measure_bodies(client)]
        for body in names:
            color = config.get("colors", {}).get(body, config.get("color"))
            if color:
                client.cmd("appearance.assign", {"bodies": [body], "color": color})
        comps = client.cmd("component.list", {}) or {}
        for comp in comps.get("components", []):
            for child in comp.get("children", []):
                stem = child.get("name", "").split(":")[0]
                if stem in names:
                    occurrences[stem] = child["id"]
        apply_view_controls(client, occurrences, view)
        return

    client.call("new_design", {"name": device.name})
    for part in config.get("parts", []):
        stl = str((device / part["stl"]).resolve())
        reply = client.cmd("file.insert_mesh", {"path": stl})
        color = part.get("color", config.get("color"))
        for body in reply.get("created_bodies", []):
            occurrences[body] = reply["occurrence"]
            if color:
                client.cmd("appearance.assign", {"bodies": [body], "color": color})

    def body_bbox(name: str) -> tuple[list[float], list[float]]:
        for body in measure_bodies(client):
            if body["name"] == name:
                return body["bbox"]["min"], body["bbox"]["max"]
        raise SolidCraftError(f"body not found: {name}")

    def name_of(part: dict) -> str:
        return part.get("body") or Path(part["stl"]).stem

    for part in config.get("parts", []):
        name = name_of(part)
        occ = occurrences.get(name)
        if occ is None:
            continue
        if part.get("center_xy"):
            lo, hi = body_bbox(name)
            move_occurrence(
                client, occ, [-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0.0]
            )
        if part.get("place_on"):
            lo, hi = body_bbox(name)
            t_lo, t_hi = body_bbox(part["place_on"])
            move_occurrence(
                client,
                occ,
                [
                    (t_lo[0] + t_hi[0]) / 2 - (lo[0] + hi[0]) / 2,
                    (t_lo[1] + t_hi[1]) / 2 - (lo[1] + hi[1]) / 2,
                    t_hi[2] - lo[2],
                ],
            )
        if part.get("translate"):
            move_occurrence(client, occ, list(part["translate"]))

    if config.get("center", True) or config.get("ground", True):
        lo, hi = bbox_of(measure_bodies(client))
        delta = [0.0, 0.0, 0.0]
        if config.get("center", True):
            delta[0] = -(lo[0] + hi[0]) / 2
            delta[1] = -(lo[1] + hi[1]) / 2
        if config.get("ground", True):
            delta[2] = -lo[2]
        for occ in occurrences.values():
            move_occurrence(client, occ, delta)

    apply_view_controls(client, occurrences, view)


def apply_studio_preset(
    client: McpClient,
    setup: str,
    preset: str | None,
    settings: dict,
    view: dict,
    allow_scene_replacement: bool,
) -> None:
    resolved = None
    if preset is not None:
        resolved = client.cmd(
            "render.preset.resolve", {"id": preset, "name": setup, "set": settings}
        )
    lighting = bool(resolved and resolved.get("requires_lighting_consent"))
    stage = bool(resolved and resolved.get("requires_stage_consent"))
    clear_stage = view.get("stage", True) is False
    set_ground = "ground_margin" in view and not clear_stage
    if (lighting or stage or clear_stage or set_ground) and not allow_scene_replacement:
        effects = []
        if lighting:
            effects.append("lighting and environment")
        if stage or clear_stage or set_ground:
            effects.append("stage")
        raise SolidCraftError(
            f"render setup would replace {' and '.join(effects)}; "
            "explicit approval is required (--allow-scene-replacement)"
        )

    if resolved is not None:
        client.cmd(
            "render.preset.apply",
            {
                "id": preset,
                "name": setup,
                "expected_revision": resolved["revision"],
                "replace_lighting_and_environment": allow_scene_replacement and lighting,
                "replace_stage": allow_scene_replacement and stage,
                "set": settings,
            },
        )
    if clear_stage:
        client.cmd("render.stage.clear", {"name": setup})
    elif set_ground:
        client.cmd(
            "render.stage.ground",
            {
                "name": setup,
                "margin_fraction": float(view["ground_margin"]),
                "replace_stage": allow_scene_replacement,
            },
        )


def render_view(
    client: McpClient,
    inputs: Path,
    config: dict,
    view_name: str,
    view: dict,
    job_method: str,
    output: Path,
    *,
    allow_scene_replacement: bool,
) -> None:
    build_scene(client, inputs, config, view)

    bodies = visible_bodies(client)
    if not bodies:
        raise SolidCraftError(f"view {view_name}: no visible bodies")
    lo, hi = bbox_of(bodies)
    merged = {**DEFAULTS, **view}
    width = int(merged["width"])
    height = int(merged["height"])
    camera = camera_for(
        lo,
        hi,
        width / height,
        float(merged["yaw_deg"]),
        float(merged["pitch_deg"]),
        float(merged["margin"]),
        float(merged["fov_deg"]),
    )
    # Explicit camera overrides (detail/macro shots).
    override = view.get("camera", {})
    if "target" in override:
        camera["target"] = override["target"]
    for key in ("yaw", "pitch", "distance", "fov"):
        if key in override:
            camera[key] = override[key]
    for deg_key, rad_key in (("yaw_deg", "yaw"), ("pitch_deg", "pitch"), ("fov_deg", "fov")):
        if deg_key in override:
            camera[rad_key] = math.radians(override[deg_key])

    samples = int(merged["samples"])
    if job_method == "gpu_path":
        job = {
            "method": "gpu_path",
            "options": {"samples": samples, "denoise": bool(merged["denoise"])},
        }
    else:
        job = {"method": "cpu_raytrace", "options": {"primary_samples": 4}}

    setup = f"sc_{view_name}"
    base_set = {
        "width": width,
        "height": height,
        "job": job,
        "camera": camera,
    }
    if "exposure_ev" in view:
        base_set["exposure_ev"] = view["exposure_ev"]
    client.cmd("render.settings.set", {"name": setup, "set": base_set})

    apply_studio_preset(
        client, setup, view.get("preset"), {"width": width, "height": height, "job": job},
        view, allow_scene_replacement,
    )
    started = client.cmd("render.start", {"setup": setup})
    job_ref = started["job"]
    timeout = float(merged["timeout"])
    t0 = time.time()
    while True:
        status = client.cmd("render.status", {"job": job_ref})
        if status.get("frame"):
            break
        if status.get("error"):
            raise SolidCraftError(f"render failed: {status['error']}")
        if time.time() - t0 > timeout:
            client.cmd("render.cancel", {"job": job_ref})
            raise SolidCraftError(f"render timed out after {timeout:.0f}s")
        time.sleep(0.5)

    client.cmd(
        "render.export",
        {
            "format": "png",
            "job": job_ref,
            "path": str(output),
            "overwrite": False,
        },
    )
    if output.is_symlink() or not output.is_file():
        raise SolidCraftError("renderer did not create a regular PNG file")
    with output.open("rb") as image:
        if image.read(8) != b"\x89PNG\r\n\x1a\n":
            raise SolidCraftError("renderer did not create a valid PNG header")


def project_file(device: Path, value: str) -> tuple[Path, Path]:
    if not isinstance(value, str) or not value:
        raise SolidCraftError("expected a relative project file path")
    relative = Path(value)
    if relative.anchor or ".." in relative.parts:
        raise SolidCraftError(f"expected a relative path inside the device: {value!r}")
    source = (device / relative).resolve()
    if not source.is_relative_to(device) or not source.is_file():
        raise SolidCraftError(f"not a regular file inside the device: {value!r}")
    return relative, source


def model_inputs(device: Path, config: dict) -> dict[Path, Path]:
    if config.get("design"):
        if config.get("parts"):
            raise SolidCraftError("use a design snapshot or mesh parts, not both")
        names, suffixes = [config["design"]], (".sc", ".design.json")
    else:
        parts = config.get("parts")
        if not isinstance(parts, list) or not parts or any(not isinstance(p, dict) for p in parts):
            raise SolidCraftError("expected a design snapshot or a nonempty parts list")
        names, suffixes = [part.get("stl") for part in parts], (".stl",)
    inputs = {}
    for value in names:
        relative, source = project_file(device, value)
        if not all(path.name.lower().endswith(suffixes) for path in (relative, source)):
            raise SolidCraftError(f"unsupported render input: {value!r}; expected {', '.join(suffixes)}")
        inputs[relative] = source
    return inputs


def output_paths(images: Path, views: dict, overwrite: bool) -> dict[str, Path]:
    if images.is_symlink():
        raise SolidCraftError("the images directory must not be a symlink")
    outputs = {}
    names = set()
    for name, view in views.items():
        filename = view.get("output", f"render-{name}.png")
        if (
            not isinstance(filename, str) or "/" in filename or "\\" in filename
            or Path(filename).anchor or Path(filename).suffix.lower() != ".png"
        ):
            raise SolidCraftError(f"view {name!r}: output must be a single PNG filename")
        if filename.casefold() in names:
            raise SolidCraftError(f"duplicate render output: {filename!r}")
        names.add(filename.casefold())
        dest = images / filename
        if dest.is_symlink() or (dest.exists() and not dest.is_file()):
            raise SolidCraftError(f"render output is not a regular file: {filename!r}")
        if dest.exists() and not overwrite:
            raise SolidCraftError(f"render output already exists: {filename!r}; use --overwrite-output with approval")
        outputs[name] = dest
    return outputs


def render_device(
    device: Path, config: dict, views: dict, *, allow_scene_replacement: bool, overwrite: bool
) -> None:
    images = device / "images"
    outputs = output_paths(images, views, overwrite)
    sources = model_inputs(device, config)
    images.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".solidcraft-render-", dir=images) as work:
        workspace = Path(work).resolve()
        inputs = workspace / "inputs"
        for relative, source in sources.items():
            staged = inputs / relative
            staged.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, staged)
        staged_outputs = workspace / "output"
        staged_outputs.mkdir()

        probe = McpClient(workspace)
        try:
            backends = probe.cmd("render.backends", {})
        finally:
            probe.close()
        gpu_ok = any(
            ex.get("id") == "gpu-path"
            and ex.get("availability", {}).get("status") == "available"
            for backend in backends.get("backends", [])
            for ex in backend.get("executors", [])
        )
        job_method = "gpu_path" if gpu_ok else "cpu_raytrace"
        if not gpu_ok:
            print("GPU path tracer unavailable; using CPU ray trace", file=sys.stderr)

        timings = {}
        for name, view in views.items():
            started = time.monotonic()
            # Isolate each view: the headless server accumulates design state.
            client = McpClient(workspace)
            try:
                render_view(
                    client, inputs, config, name, view, job_method,
                    staged_outputs / outputs[name].name,
                    allow_scene_replacement=allow_scene_replacement,
                )
            finally:
                client.close()
            timings[name] = time.monotonic() - started

        # Stage all views first so a refused scene change cannot publish a partial render.
        outputs = output_paths(images, views, overwrite)
        for name, dest in outputs.items():
            staged = staged_outputs / dest.name
            if overwrite:
                os.replace(staged, dest)
            else:
                os.link(staged, dest)  # atomic no-clobber, on the same filesystem
            print(f"[{device.name}] {name}: {dest.relative_to(device)} ({timings[name]:.1f}s, {job_method})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", nargs="?", default=".", help="device directory")
    parser.add_argument(
        "--config", default="src/render.json", help="render config relative to device"
    )
    parser.add_argument("--only", action="append", help="render only these view(s)")
    parser.add_argument("--list", action="store_true", help="list views and exit")
    parser.add_argument(
        "--allow-scene-replacement", action="store_true",
        help="allow replacing lighting, environment or stage in the temporary render scene",
    )
    parser.add_argument(
        "--overwrite-output", action="store_true", help="allow replacing existing output PNGs"
    )
    args = parser.parse_args()

    try:
        device = Path(args.device).resolve(strict=True)
        _, cfg_path = project_file(device, args.config)
        config = json.loads(cfg_path.read_text())
        if not isinstance(config, dict):
            raise SolidCraftError("render config must be a JSON object")
        views = config.get("views") or {"hero": {}, "top": {"yaw_deg": 0.0, "pitch_deg": 89.9}}
        if not isinstance(views, dict) or any(v is not None and not isinstance(v, dict) for v in views.values()):
            raise SolidCraftError("render views must be keyed by name")
        if args.list:
            for name in views:
                print(name)
            return 0
        if args.only:
            missing = [name for name in args.only if name not in views]
            if missing:
                raise SolidCraftError(f"unknown view(s): {missing!r}")
            views = {name: views[name] for name in args.only}
        render_device(
            device, config, {name: view or {} for name, view in views.items()},
            allow_scene_replacement=args.allow_scene_replacement,
            overwrite=args.overwrite_output,
        )
    except (OSError, SolidCraftError, ValueError) as exc:
        print(f"render: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
