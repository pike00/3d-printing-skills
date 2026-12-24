#!/usr/bin/env -S uv run --offline --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["trimesh[easy]>=4.0", "numpy", "scikit-image>=0.22", "pydantic-settings>=2.0"]
# ///
"""Auto-repair non-manifold STLs (downloaded minis, scan exports, etc).

Sculpted/downloaded STLs are frequently a soup of disconnected shells (body,
each spike/strap/accessory as its own shell) with a handful of stray export
artifacts and a few genuinely broken shells (open boundary loops, or edges
shared by 3+ faces). Splitting into shells and fixing each independently does
far less damage than remeshing the whole model, and most shells only need the
cheap tiers below.

Repair runs per connected-component shell, escalating only as needed:
  0. drop        -- shells at/below --min-faces are stray export debris
                     (single floating triangles etc), not real geometry.
  1. fill_holes  -- trimesh's own hole-filling after a standard process()
                     pass (merge vertices, drop degenerate/duplicate faces,
                     fix normals). Zero surface-detail loss.
  2. broken_faces -- drop faces trimesh flags as broken, then refill holes.
                     Cheap, still zero/near-zero detail loss.
  3. voxel remesh -- last resort for shells still non-watertight (usually
                     true non-manifold edges, which trimesh has no direct
                     fix for). Always produces a watertight result, at the
                     cost of surface detail on that shell only (marching
                     cubes at bbox-diagonal / --voxel-divisor pitch).

Every escalation is reported locally. Check which shells needed the voxel
tier before trusting the surface quality.

Usage:
    uv run --offline --script repair_mesh.py model.stl                   # report
    uv run --offline --script repair_mesh.py model.stl --write           # write a sibling
    uv run --offline --script repair_mesh.py model.stl --write --no-voxel

`--no-voxel` skips the lossy tier-3 voxel remesh and instead reports any shells it could
not close as `unresolved` (they carry true non-manifold edges, which trimesh cannot fix).
Use it on display minis where surface fidelity matters: if it leaves unresolved shells,
escalate via prepare-3d-model to PyMeshLab's `repair_non_manifold_edges` rather than
accepting the blocky voxel result.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import trimesh
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Repair tuning (all non-secret, env-overridable with REPAIR_MESH_ prefix)."""

    model_config = SettingsConfigDict(env_prefix="REPAIR_MESH_", extra="ignore")
    min_faces: int = 4  # shells at/below this face count are dropped as debris
    voxel_divisor: float = 200.0  # tier-3 pitch = shell bbox diagonal / this


def find_stls(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            out.extend(sorted(p.rglob("*.stl")) + sorted(p.rglob("*.STL")))
        elif p.is_file():
            out.append(p)
        else:
            matches = sorted(Path().glob(raw))
            out.extend(m for m in matches if m.is_file())
    seen: set[Path] = set()
    uniq = []
    for p in out:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            uniq.append(p)
    return uniq


def edge_defect_counts(mesh: trimesh.Trimesh) -> tuple[int, int]:
    counts = Counter(tuple(e) for e in mesh.edges_sorted)
    boundary = sum(1 for n in counts.values() if n == 1)
    nonmanifold = sum(1 for n in counts.values() if n not in (1, 2))
    return boundary, nonmanifold


def voxel_remesh(shell: trimesh.Trimesh, divisor: float) -> trimesh.Trimesh | None:
    diag = float((shell.extents**2).sum() ** 0.5)
    if diag <= 0:
        return None
    pitch = diag / divisor
    try:
        vox = shell.voxelized(pitch=pitch).fill()
        remeshed = vox.marching_cubes.copy()
        remeshed.apply_transform(vox.transform)
    except Exception:
        return None
    return remeshed if remeshed.is_watertight else None


def repair_mesh(
    mesh: trimesh.Trimesh, settings: Settings, no_voxel: bool = False
) -> tuple[trimesh.Trimesh, dict]:
    """Repair `mesh` shell-by-shell. Returns (repaired_mesh, report).

    When `no_voxel` is set, the lossy tier-3 voxel remesh is skipped; shells that survive
    the lossless tiers non-watertight are kept as-is and counted as `unresolved` (they hold
    true non-manifold edges — escalate those to PyMeshLab).
    """
    report = {"dropped_noise": 0, "tier1_fixed": 0, "tier1b_fixed": 0, "tier3_fixed": 0, "unresolved": 0}
    kept = []
    for shell in mesh.split(only_watertight=False):
        if len(shell.faces) <= settings.min_faces:
            report["dropped_noise"] += 1
            continue

        shell.process(validate=True)
        trimesh.repair.fill_holes(shell)
        if shell.is_watertight:
            report["tier1_fixed"] += 1
            kept.append(shell)
            continue

        broken = trimesh.repair.broken_faces(shell)
        if len(broken):
            mask = np.ones(len(shell.faces), dtype=bool)
            mask[broken] = False
            shell.update_faces(mask)
            shell.remove_unreferenced_vertices()
            trimesh.repair.fill_holes(shell)
        if shell.is_watertight:
            report["tier1b_fixed"] += 1
            kept.append(shell)
            continue

        remeshed = None if no_voxel else voxel_remesh(shell, settings.voxel_divisor)
        if remeshed is not None:
            report["tier3_fixed"] += 1
            kept.append(remeshed)
        else:
            report["unresolved"] += 1
            kept.append(shell)  # keep best-effort geometry even if still imperfect

    combined = trimesh.util.concatenate(kept) if kept else mesh
    return combined, report


def diagnose(mesh: trimesh.Trimesh) -> dict:
    boundary, nonmanifold = edge_defect_counts(mesh)
    return {
        "watertight": mesh.is_watertight,
        "bodies": mesh.body_count,
        "boundary_edges": boundary,
        "nonmanifold_edges": nonmanifold,
    }


def output_path(src: Path, write: bool, in_place: bool, output_dir: Path | None) -> Path:
    if in_place:
        return src
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir / src.name
    return src.with_suffix(".repaired.stl")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="STL file(s), directory (recursed), or glob")
    ap.add_argument("--write", action="store_true", help="actually repair and save; default is dry-run report")
    ap.add_argument("--in-place", action="store_true", help="overwrite the input STL instead of writing a sibling")
    ap.add_argument("--output-dir", type=Path, help="write repaired STLs into this directory instead")
    ap.add_argument("--no-voxel", action="store_true",
                    help="skip the lossy tier-3 voxel remesh; report unresolvable shells instead")
    args = ap.parse_args()

    settings = Settings()
    stls = find_stls(args.paths)
    if not stls:
        print("no .stl files matched", file=sys.stderr)
        return 1

    exit_code = 0
    for stl in stls:
        mesh = trimesh.load(stl, force="mesh")
        before = diagnose(mesh)
        if before["watertight"]:
            print(f"{stl}: already watertight (bodies={before['bodies']})")
            continue

        repaired, rep = repair_mesh(mesh, settings, no_voxel=args.no_voxel)
        after = diagnose(repaired)
        status = "OK" if after["watertight"] else "INCOMPLETE"
        if not after["watertight"]:
            exit_code = 1
        print(
            f"{stl}: {status}  before(bodies={before['bodies']} boundary={before['boundary_edges']} "
            f"nonmanifold={before['nonmanifold_edges']})  after(bodies={after['bodies']} "
            f"boundary={after['boundary_edges']} nonmanifold={after['nonmanifold_edges']})  "
            f"[dropped={rep['dropped_noise']} tier1={rep['tier1_fixed']} "
            f"tier1b={rep['tier1b_fixed']} tier3-voxel={rep['tier3_fixed']} "
            f"unresolved={rep['unresolved']}]"
        )
        if rep["unresolved"]:
            print(
                f"  {rep['unresolved']} shell(s) hold true non-manifold edges trimesh cannot "
                "fix. Escalate (lossless): PyMeshLab repair_non_manifold_edges "
                "(prepare-3d-model skill: scripts/nonmanifold_repair.py)."
            )
        if args.write:
            dest = output_path(stl, args.write, args.in_place, args.output_dir)
            repaired.export(dest)
            print(f"  -> wrote {dest}")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
