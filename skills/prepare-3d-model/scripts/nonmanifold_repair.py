#!/usr/bin/env -S uv run --offline --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pymeshlab>=2023.12"]
# ///
"""Losslessly repair TRUE non-manifold edges/vertices in a mesh via PyMeshLab.

This is the escalation step for prepare-3d-model. Reach for it only when the
bundled `repair_mesh.py --no-voxel` reports it cannot close non-manifold
edges (edges shared by 3+ faces) — a defect trimesh cannot fix. Unlike repair_mesh.py's
voxel-remesh fallback, PyMeshLab's `meshing_repair_non_manifold_edges` preserves surface
detail (it removes/splits only the offending faces), so display minis keep their sculpt.

Pipeline: repair non-manifold vertices -> repair non-manifold edges (remove faces) ->
close resulting holes -> report before/after topology. Idempotent on already-clean meshes.

Security: PyMeshLab parses attacker-controlled downloaded meshes. This script takes only
argv paths (no shell interpolation), never executes embedded scripts, and writes to an
explicit output path. It does NOT touch .3mf ZIP internals. See the skill's security notes.

Usage:
    ./nonmanifold_repair.py model.stl                 # -> model.repaired.stl
    ./nonmanifold_repair.py model.stl -o fixed.stl
    ./nonmanifold_repair.py model.stl --in-place      # overwrite input
    ./nonmanifold_repair.py model.stl --split-vertices # method 1 (default: remove faces)
    ./nonmanifold_repair.py model.stl --max-hole 60   # cap hole-fill size (edges)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pymeshlab

# meshing_repair_non_manifold_edges `method`: 0 = Remove Faces, 1 = Split Vertices.
METHOD_REMOVE_FACES = 0
METHOD_SPLIT_VERTICES = 1

REPORT_KEYS = (
    "is_mesh_two_manifold",
    "non_two_manifold_edges",
    "non_two_manifold_vertices",
    "boundary_edges",
    "number_holes",
    "connected_components_number",
    "faces_number",
)


def topo(ms: pymeshlab.MeshSet) -> dict:
    m = ms.get_topological_measures()
    return {k: m[k] for k in REPORT_KEYS if k in m}


def fmt(t: dict) -> str:
    return (
        f"manifold={t.get('is_mesh_two_manifold')} "
        f"nm_edges={t.get('non_two_manifold_edges')} "
        f"nm_verts={t.get('non_two_manifold_vertices')} "
        f"holes={t.get('number_holes')} "
        f"boundary_edges={t.get('boundary_edges')} "
        f"bodies={t.get('connected_components_number')} "
        f"faces={t.get('faces_number')}"
    )


def repair(src: Path, dest: Path, method: int, max_hole: int) -> int:
    ms = pymeshlab.MeshSet()
    ms.load_new_mesh(str(src))
    before = topo(ms)
    print(f"BEFORE: {fmt(before)}")

    # Order matters: clear non-manifold vertices first, then edges, then close the holes
    # that removing offending faces opens up.
    ms.meshing_repair_non_manifold_vertices()
    ms.meshing_repair_non_manifold_edges(method=method)
    if max_hole > 0:
        ms.meshing_close_holes(maxholesize=max_hole, selfintersection=False)

    after = topo(ms)
    print(f"AFTER:  {fmt(after)}")

    ms.save_current_mesh(str(dest))
    print(f"-> wrote {dest}")

    ok = bool(after.get("is_mesh_two_manifold")) and int(after.get("non_two_manifold_edges", 0)) == 0
    if not ok:
        print(
            "WARN: mesh still non-manifold after PyMeshLab. Last resort: Blender "
            "`Make Manifold` (scripts/make_manifold.py).",
            file=sys.stderr,
        )
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="input mesh (STL/OBJ/PLY/...)")
    ap.add_argument("-o", "--output", type=Path, help="output path (default: <stem>.repaired.stl)")
    ap.add_argument("--in-place", action="store_true", help="overwrite the input file")
    ap.add_argument("--split-vertices", action="store_true",
                    help="use Split Vertices (method 1) instead of Remove Faces (method 0)")
    ap.add_argument("--max-hole", type=int, default=30,
                    help="max hole size (edges) to close after edge repair; 0 disables (default 30)")
    args = ap.parse_args()

    if not args.input.is_file():
        print(f"error: no such file: {args.input}", file=sys.stderr)
        return 2

    dest = args.input if args.in_place else (args.output or args.input.with_suffix(".repaired.stl"))
    method = METHOD_SPLIT_VERTICES if args.split_vertices else METHOD_REMOVE_FACES
    return repair(args.input, dest, method, args.max_hole)


if __name__ == "__main__":
    sys.exit(main())
