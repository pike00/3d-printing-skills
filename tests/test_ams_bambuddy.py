"""Bambuddy REST tray semantics at the X1C slice-confirmation boundary."""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/print-prep/scripts"))

import ams_bambuddy as ams  # noqa: E402
from slice_brief import match_ams  # noqa: E402


def status_with(*trays, external=None, connected=True):
    by_id = {tray["id"]: tray for tray in trays}
    return {
        "connected": connected,
        "ams": [{"id": 0, "tray": [by_id.get(i, {"id": i, "state": 9}) for i in range(4)]}],
        "vt_tray": external or [],
    }


def test_loaded_black_filament_matches_using_bambuddy_rgba():
    status = status_with(
        {"id": 1, "exists": True, "state": 11, "tray_type": "PLA", "tray_color": "000000FF", "remain": 73},
        {"id": 2, "exists": False, "tray_type": "ASA"},  # stale material on a physically empty tray
    )
    slots = ams.parse_status(status)
    assert [(s.index, s.material, s.color, s.remaining) for s in slots] == [(2, "pla", "000000", 0.73)]
    match = match_ams("PLA", "000000", slots)
    assert match.match == "ok" and match.slots == [2]
    assert match_ams("ASA", None, slots).match == "needs_swap"
    assert match_ams("PLA", "FFFFFF", slots).match == "color_mismatch"


def test_external_spool_is_a_separate_slot():
    status = {"connected": True, "ams": [], "vt_tray": [
        {"id": 254, "tray_type": "PETG", "tray_color": "FFFFFFFF", "remain": -1},
    ]}
    slots = ams.parse_status(status)
    assert [(s.index, s.material, s.remaining) for s in slots] == [(0, "petg", None)]
    assert match_ams("PETG", None, slots).slots == [0]


def test_reported_empty_trays_require_a_swap():
    inventory = ams.parse_status(status_with())
    assert inventory == []
    assert match_ams("PLA", None, inventory).match == "needs_swap"


@pytest.mark.parametrize("status", [
    status_with({"id": 1, "tray_type": "PLA"}, connected=False),
    {"connected": True, "ams": [], "vt_tray": []},
    {"connected": True, "ams": [{"id": 0, "tray": [{"id": 0, "state": 9}]}], "vt_tray": []},
    status_with({"id": 1, "exists": True, "state": 9, "tray_type": ""}),
])
def test_missing_or_unidentified_status_does_not_establish_empty_inventory(status):
    with pytest.raises(ams.InventoryUnavailable):
        ams.parse_status(status)


def test_selects_requested_x1c_without_treating_another_device_as_a_match(monkeypatch):
    base = "https://bambuddy.example.invalid"
    status = status_with({"id": 0, "tray_type": "PETG", "exists": True})
    responses = {
        f"{base}/api/v1/printers/": [
            {"id": 1, "model": "X1C", "is_active": True},
            {"id": 2, "model": "P1S", "is_active": True},
            {"id": 3, "model": "X1 Carbon", "is_active": True},
        ],
        f"{base}/api/v1/printers/3/status": {"id": 3, **status},
    }

    def fetch(request, *, timeout):
        assert request.get_method() == "GET"
        return io.StringIO(json.dumps(responses[request.full_url]))

    monkeypatch.setattr(ams, "urlopen", fetch)
    with pytest.raises(ams.InventoryUnavailable, match="more than one"):
        ams.read_x1c(base, "read-only-test-key", None)
    with pytest.raises(ams.InventoryUnavailable, match="no matching active X1C"):
        ams.read_x1c(base, "read-only-test-key", 2)
    printer_id, slots = ams.read_x1c(base, "read-only-test-key", 3)
    assert printer_id == 3 and match_ams("PETG", None, slots).slots == [1]

    responses[f"{base}/api/v1/printers/3/status"]["id"] = 1
    with pytest.raises(ams.InventoryUnavailable, match="selected X1C"):
        ams.read_x1c(base, "read-only-test-key", 3)


def test_missing_credential_is_unknown_not_an_empty_json_response(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["ams_bambuddy.py"])
    monkeypatch.setenv("BAMBUDDY_URL", "https://bambuddy.example.invalid")
    monkeypatch.delenv("BAMBUDDY_API_KEY", raising=False)
    assert ams.main() == 1
    captured = capsys.readouterr()
    assert "inventory unknown" in captured.err
    assert not captured.out
