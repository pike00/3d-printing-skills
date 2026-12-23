# /// script
# requires-python = ">=3.10"
# dependencies = ["PyYAML>=6"]
# ///
"""Read live X1C filament inventory from Bambuddy; never change printer state."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from slice_brief import Slot, match_ams


class InventoryUnavailable(ValueError):
    """The response cannot establish the current inventory."""


def parse_status(status: object) -> list[Slot]:
    """Normalize the Bambuddy printer-status response to the brief's slot format."""
    if not isinstance(status, dict) or status.get("connected") is not True:
        raise InventoryUnavailable("Bambuddy does not report the X1C connected")
    units, external = status.get("ams"), status.get("vt_tray")
    if not isinstance(units, list) or not isinstance(external, list):
        raise InventoryUnavailable("Bambuddy did not report the tray lists")

    slots: dict[int, Slot | None] = {}

    def add(tray: dict, index: int) -> None:
        if index in slots:
            raise InventoryUnavailable("Bambuddy reported a duplicate tray")
        exists = tray.get("exists")
        empty = exists is False or (exists is None and tray.get("state") == 9)
        material = str(tray.get("tray_type") or "").strip().casefold()
        if empty or (index == 0 and exists is None and not material):
            slots[index] = None
            return
        if material in {"", "?", "unknown"}:
            raise InventoryUnavailable(f"Bambuddy has not identified the filament in slot {index}")
        color = str(tray.get("tray_color") or "").lower().removeprefix("#")
        rgb = color[:6] if re.fullmatch(r"[0-9a-f]{6}(?:[0-9a-f]{2})?", color) else None
        if len(color) == 8 and color.endswith("00"):
            rgb = None
        remain = tray.get("remain")
        # Bambuddy also emits zero when the firmware does not report it.
        remaining = remain / 100 if type(remain) is int and 0 < remain <= 100 else None
        slots[index] = Slot(index, material, rgb, remaining)

    for unit in units:
        if not isinstance(unit, dict) or type(unit.get("id")) is not int:
            raise InventoryUnavailable("Bambuddy did not identify an AMS unit")
        unit_id, trays = unit["id"], unit.get("tray")
        if not 0 <= unit_id < 4 or not isinstance(trays, list) or len(trays) != 4:
            raise InventoryUnavailable("Bambuddy did not report a complete four-slot AMS unit")
        for tray in trays:
            tray_id = tray.get("id") if isinstance(tray, dict) else None
            if type(tray_id) is not int or not 0 <= tray_id < 4:
                raise InventoryUnavailable("Bambuddy did not identify an AMS tray")
            add(tray, 4 * unit_id + tray_id + 1)

    for tray in external:
        if not isinstance(tray, dict) or tray.get("id") != 254:
            raise InventoryUnavailable("Bambuddy did not identify the X1C external holder")
        add(tray, 0)

    if not slots or (not units and slots[0] is None):
        raise InventoryUnavailable("Bambuddy has not reported AMS trays or an identified external spool")
    return [slot for index in sorted(slots) if (slot := slots[index]) is not None]


def _get(base_url: str, api_key: str, path: str) -> object:
    request = Request(f"{base_url}/api/v1/{path}", headers={"Accept": "application/json"}, method="GET")
    request.add_unredirected_header("X-API-Key", api_key)
    try:
        with urlopen(request, timeout=10) as response:
            return json.load(response)
    except HTTPError as exc:
        raise InventoryUnavailable(f"Bambuddy returned HTTP {exc.code}") from exc
    except (URLError, TimeoutError) as exc:
        raise InventoryUnavailable("Bambuddy could not be reached over HTTPS") from exc
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise InventoryUnavailable("Bambuddy did not return JSON") from exc


def read_x1c(base_url: str, api_key: str, printer_id: int | None) -> tuple[int, list[Slot]]:
    base_url = base_url.strip().rstrip("/")
    try:
        url = urlsplit(base_url)
    except ValueError as exc:
        raise InventoryUnavailable("BAMBUDDY_URL is not a valid HTTPS service URL") from exc
    if url.scheme != "https" or not url.hostname or url.username is not None or url.query or url.fragment:
        raise InventoryUnavailable("set BAMBUDDY_URL to the trusted HTTPS service URL without credentials")
    if not api_key:
        raise InventoryUnavailable("BAMBUDDY_API_KEY is not set; use an approved read-status key")
    printers = _get(base_url, api_key, "printers/")
    if not isinstance(printers, list):
        raise InventoryUnavailable("Bambuddy did not return a printer list")
    candidates = [
        printer["id"] for printer in printers
        if isinstance(printer, dict) and type(printer.get("id")) is int
        and printer.get("is_active") is True
        and str(printer.get("model") or "").upper().replace(" ", "") in {"X1C", "X1CARBON"}
        and (printer_id is None or printer["id"] == printer_id)
    ]
    if not candidates:
        raise InventoryUnavailable("no matching active X1C in Bambuddy")
    if len(candidates) != 1:
        raise InventoryUnavailable("more than one active X1C in Bambuddy; specify --printer-id")
    selected = candidates[0]
    status = _get(base_url, api_key, f"printers/{selected}/status")
    if not isinstance(status, dict) or status.get("id") != selected:
        raise InventoryUnavailable("Bambuddy did not identify the selected X1C in its status")
    return selected, parse_status(status)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--printer-id", type=int, help="Bambuddy ID, required if multiple active X1Cs exist")
    parser.add_argument("--material", help="Assess this material against the live inventory")
    parser.add_argument("--color", help="Optional color to match, using the tray's RRGGBB if known")
    args = parser.parse_args()
    if args.color is not None and not args.material:
        parser.error("--color requires --material")
    try:
        printer_id, slots = read_x1c(
            os.environ.get("BAMBUDDY_URL", ""), os.environ.get("BAMBUDDY_API_KEY", "").strip(), args.printer_id
        )
    except InventoryUnavailable as exc:
        print(f"Bambuddy inventory unknown: {exc}", file=sys.stderr)
        return 1
    result = {"printer_id": printer_id, "slots": [asdict(slot) for slot in slots]}
    if args.material:
        color = args.color.strip().removeprefix("#") if args.color is not None else None
        result["assessment"] = asdict(match_ams(args.material, color, slots))
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
