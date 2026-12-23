"""Tests for the print-prep brief schema, confirm gate, and AMS match."""
from __future__ import annotations

import sys
from pathlib import Path

BIN = Path(__file__).resolve().parents[1] / "skills/print-prep/scripts"
sys.path.insert(0, str(BIN))

import slice_brief as sb  # noqa: E402


def test_ams_ok_when_material_and_color_present():
    slots = [sb.Slot(index=1, material="pla", color="black", remaining=0.8)]
    r = sb.match_ams("pla", "black", slots)
    assert r.match == "ok"


def test_ams_needs_swap_when_material_missing():
    slots = [sb.Slot(index=1, material="petg", color="black", remaining=0.5)]
    r = sb.match_ams("pla", None, slots)
    assert r.match == "needs_swap"


def test_ams_color_mismatch():
    slots = [sb.Slot(index=1, material="pla", color="white", remaining=0.5)]
    r = sb.match_ams("pla", "black", slots)
    assert r.match == "color_mismatch"


def test_skip_confirm_requires_ams_ok():
    brief = sb.Brief(
        material="pla",
        quality="standard",
        orient_mode="auto",
        source_mode="import-stl",
        confirm="required",
        ams_match="needs_swap",
    )
    assert sb.should_skip_confirm(brief, mesh_ok=True) is False


def test_skip_confirm_happy_path():
    brief = sb.Brief(
        material="pla",
        quality="standard",
        orient_mode="auto",
        source_mode="import-stl",
        confirm="skipped",
        ams_match="ok",
        intent_fully_specified=True,
    )
    assert sb.should_skip_confirm(brief, mesh_ok=True) is True


def test_never_skip_on_constraint_orient():
    brief = sb.Brief(
        material="pla",
        quality="standard",
        orient_mode="constraint",
        source_mode="import-stl",
        confirm="required",
        ams_match="ok",
        intent_fully_specified=True,
    )
    assert sb.should_skip_confirm(brief, mesh_ok=True) is False


def test_ams_match_casefold():
    slots = [sb.Slot(index=1, material="PLA", color="Black", remaining=0.5)]
    r = sb.match_ams("pla", "black", slots)
    assert r.match == "ok"


def test_ams_ok_when_requested_color_empty():
    slots = [sb.Slot(index=1, material="pla", color="white", remaining=0.5)]
    r = sb.match_ams("pla", None, slots)
    assert r.match == "ok"
    r = sb.match_ams("pla", "", slots)
    assert r.match == "ok"


def test_skip_confirm_never_on_bad_mesh():
    brief = sb.Brief(
        material="pla",
        quality="standard",
        orient_mode="auto",
        source_mode="import-stl",
        confirm="skipped",
        ams_match="ok",
        intent_fully_specified=True,
    )
    assert sb.should_skip_confirm(brief, mesh_ok=False) is False


def test_skip_confirm_never_on_color_mismatch_or_unknown():
    base = dict(
        material="pla",
        quality="standard",
        orient_mode="auto",
        source_mode="import-stl",
        confirm="skipped",
        intent_fully_specified=True,
    )
    for match in ("color_mismatch", "unknown"):
        brief = sb.Brief(**base, ams_match=match)
        assert sb.should_skip_confirm(brief, mesh_ok=True) is False


def test_skip_confirm_never_on_find_options():
    brief = sb.Brief(
        material="pla",
        quality="standard",
        orient_mode="auto",
        source_mode="find-options",
        confirm="skipped",
        ams_match="ok",
        intent_fully_specified=True,
    )
    assert sb.should_skip_confirm(brief, mesh_ok=True) is False


def test_brief_yaml_round_trip():
    brief = sb.Brief(
        printer="x1c",
        material="pla",
        color=None,
        quality="standard",
        supports="auto",
        orient_mode="auto",
        orient_notes="",
        arrange="auto",
        confirm="required",
        source_mode="import-stl",
        ams_match="ok",
        ams_slots=[sb.Slot(index=1, material="pla", color="black", remaining=0.8)],
        ams_note="",
    )
    text = sb.dumps(brief)
    loaded = sb.loads(text)
    assert loaded.printer == "x1c"
    assert loaded.material == "pla"
    assert loaded.color is None
    assert loaded.orient_mode == "auto"
    assert loaded.ams_match == "ok"
    assert len(loaded.ams_slots) == 1
    assert loaded.ams_slots[0].material == "pla"
