#!/usr/bin/env python3
"""Files-only X1C job brief, confirmation gate, and filament matching."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any

import yaml

AMS_MATCH_VALUES = frozenset({"ok", "color_mismatch", "needs_swap", "unknown"})
CONFIRM_VALUES = frozenset({"required", "skipped"})
ORIENT_MODES = frozenset({"as-is", "auto", "constraint"})
QUALITY_VALUES = frozenset({"draft", "standard", "high", "strength"})
SOURCE_MODES = frozenset({"build", "import-stl", "find-options"})
SUPPORTS_VALUES = frozenset({"none", "auto", "everywhere"})

_INTENT_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bfind\s+options?\b"), "find-options"),
    (re.compile(r"\b(makerworld|printables)\b"), "find-options"),
    (re.compile(r"\bsearch\s+(for\s+)?options\b"), "find-options"),
    (
        re.compile(
            r"\.stl\b|\bstl\b|\buse\s+this\s+stl\b|\bslice\s+this\b|\battach(?:ed|ment)?\b"
        ),
        "import-stl",
    ),
    (re.compile(r"\bbuild\b|\bdesign\s+(?:a|me|from)\b"), "build"),
)


@dataclass
class Slot:
    index: int
    material: str
    color: str | None = None
    remaining: float | None = None


@dataclass
class AmsResult:
    match: str
    slots: list[int] = field(default_factory=list)
    note: str = ""


@dataclass
class Brief:
    material: str
    quality: str = "standard"
    orient_mode: str = "auto"
    source_mode: str = "import-stl"
    confirm: str = "required"
    ams_match: str = "unknown"
    printer: str = "x1c"
    color: str | None = None
    supports: str = "auto"
    orient_notes: str = ""
    arrange: str = "auto"
    ams_slots: list[Slot] = field(default_factory=list)
    ams_note: str = ""
    intent_fully_specified: bool = False


def infer_source_mode(text: str) -> str:
    """Classify user prose into new-model / brief source_mode."""
    normalized = text.strip().casefold()
    for pattern, mode in _INTENT_RULES:
        if pattern.search(normalized):
            return mode
    return "import-stl"


def _norm_material(value: str | None) -> str:
    return (value or "").strip().casefold()


def _norm_color(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    if not stripped:
        return None
    return stripped.casefold()


def _material_matches(requested: str, slot_material: str) -> bool:
    return _norm_material(requested) == _norm_material(slot_material)


def _color_matches(requested: str | None, slot_color: str | None) -> bool:
    req = _norm_color(requested)
    if req is None:
        return True
    slot = _norm_color(slot_color)
    if slot is None:
        return False
    return req == slot


def match_ams(material: str, color: str | None, slots: list[Slot]) -> AmsResult:
    """Compare requested material/color against AMS tray inventory."""
    material_hits: list[Slot] = [
        slot for slot in slots if _material_matches(material, slot.material)
    ]
    if not material_hits:
        return AmsResult(
            match="needs_swap",
            note=f"Swap in {material.strip() or material}",
        )

    color_hits = [
        slot
        for slot in material_hits
        if _color_matches(color, slot.color)
    ]
    if color_hits:
        indices = [slot.index for slot in color_hits]
        note = f"Material in slot(s) {', '.join(str(i) for i in indices)}"
        return AmsResult(match="ok", slots=indices, note=note)

    if _norm_color(color) is None:
        indices = [slot.index for slot in material_hits]
        note = f"Material in slot(s) {', '.join(str(i) for i in indices)}"
        return AmsResult(match="ok", slots=indices, note=note)

    indices = [slot.index for slot in material_hits]
    note = (
        f"Material in slot(s) {', '.join(str(i) for i in indices)} "
        f"but color differs from requested {color}"
    )
    return AmsResult(match="color_mismatch", slots=indices, note=note)


def should_skip_confirm(brief: Brief, mesh_ok: bool) -> bool:
    """Lean-A confirm gate: skip only when every skip rule holds."""
    if brief.confirm != "skipped":
        return False
    if not brief.intent_fully_specified:
        return False
    if brief.orient_mode not in {"as-is", "auto"}:
        return False
    if not mesh_ok:
        return False
    if brief.source_mode not in {"import-stl", "build"}:
        return False
    if brief.ams_match != "ok":
        return False
    return True


def _slot_to_dict(slot: Slot) -> dict[str, Any]:
    out: dict[str, Any] = {
        "index": slot.index,
        "material": slot.material,
    }
    if slot.color is not None:
        out["color"] = slot.color
    if slot.remaining is not None:
        out["remaining"] = slot.remaining
    return out


def _slot_from_dict(data: dict[str, Any]) -> Slot:
    return Slot(
        index=int(data["index"]),
        material=str(data["material"]),
        color=data.get("color"),
        remaining=data.get("remaining"),
    )


def brief_to_dict(brief: Brief) -> dict[str, Any]:
    orient: dict[str, Any] = {"mode": brief.orient_mode}
    if brief.orient_notes:
        orient["notes"] = brief.orient_notes

    ams: dict[str, Any] = {
        "match": brief.ams_match,
        "slots": [_slot_to_dict(slot) for slot in brief.ams_slots],
    }
    if brief.ams_note:
        ams["note"] = brief.ams_note

    out: dict[str, Any] = {
        "printer": brief.printer,
        "material": brief.material,
        "color": brief.color,
        "quality": brief.quality,
        "supports": brief.supports,
        "orient": orient,
        "arrange": brief.arrange,
        "confirm": brief.confirm,
        "source_mode": brief.source_mode,
        "ams": ams,
    }
    return out


def brief_from_dict(data: dict[str, Any]) -> Brief:
    orient = data.get("orient") or {}
    ams = data.get("ams") or {}
    slots_raw = ams.get("slots") or []

    return Brief(
        printer=str(data.get("printer", "x1c")),
        material=str(data["material"]),
        color=data.get("color"),
        quality=str(data.get("quality", "standard")),
        supports=str(data.get("supports", "auto")),
        orient_mode=str(orient.get("mode", "auto")),
        orient_notes=str(orient.get("notes", "")),
        arrange=str(data.get("arrange", "auto")),
        confirm=str(data.get("confirm", "required")),
        source_mode=str(data.get("source_mode", "import-stl")),
        ams_match=str(ams.get("match", "unknown")),
        ams_slots=[_slot_from_dict(item) for item in slots_raw],
        ams_note=str(ams.get("note", "")),
    )


def dumps(brief: Brief) -> str:
    return yaml.safe_dump(
        brief_to_dict(brief),
        sort_keys=False,
        default_flow_style=False,
        allow_unicode=True,
    )


def loads(text: str) -> Brief:
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("brief YAML must be a mapping")
    return brief_from_dict(data)
