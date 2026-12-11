"""Pure helpers that turn everHome device data into cover behaviour.

Kept free of Home Assistant imports so they can be tested on their own.
The everHome API documents device fields but not the action keys a shutter
offers, so these helpers look for the usual names and fall back gracefully.
"""

from __future__ import annotations

from typing import Any, Optional

# everHome device subtypes that behave like a cover in Home Assistant.
COVER_SUBTYPES = {"shutter", "awning", "blind", "curtain", "garagedoor"}

# Candidate action keys, in order of preference. An awning goes "out" to open.
OPEN_KEYS = ("up", "open", "out", "raise")
CLOSE_KEYS = ("down", "close", "in", "lower")
STOP_KEYS = ("stop", "halt", "pause")

# Values of states.general / states.state that mean open or closed.
OPEN_STATES = {"up", "open", "out", "opened"}
CLOSED_STATES = {"down", "closed", "close", "in"}


def is_cover(device: dict[str, Any]) -> bool:
    """Whether a device should become a cover entity."""
    return str(device.get("subtype") or "").lower() in COVER_SUBTYPES and not device.get("disabled")


def action_keys(device: dict[str, Any]) -> list[str]:
    """All action keys the device offers, lower-cased, in the API's order."""
    keys = []
    for action in device.get("actions") or []:
        key = action.get("key") if isinstance(action, dict) else action
        if isinstance(key, str) and key:
            keys.append(key)
    return keys


def _find(keys: list[str], candidates: tuple[str, ...]) -> Optional[str]:
    lower = {k.lower(): k for k in keys}
    for wanted in candidates:
        if wanted in lower:
            return lower[wanted]
    return None


def cover_actions(device: dict[str, Any]) -> dict[str, Optional[str]]:
    """The device's own keys for open, close and stop (None where it has none).

    An awning extends ("out") to give shade, which Home Assistant calls open.
    """
    keys = action_keys(device)
    if str(device.get("subtype") or "").lower() == "awning":
        open_key = _find(keys, ("out", "open", "down", "up"))
        close_key = _find(keys, ("in", "close", "up", "down"))
        if open_key == close_key:
            close_key = None
    else:
        open_key = _find(keys, OPEN_KEYS)
        close_key = _find(keys, CLOSE_KEYS)
    return {"open": open_key, "close": close_key, "stop": _find(keys, STOP_KEYS)}


def is_closed(device: dict[str, Any]) -> Optional[bool]:
    """True/False from the device's reported state, None when it reports nothing usable."""
    states = device.get("states") or {}
    if not isinstance(states, dict):
        return None
    awning = str(device.get("subtype") or "").lower() == "awning"
    for name in ("state", "general"):
        value = states.get(name)
        if isinstance(value, dict):
            value = value.get("value")
        if not isinstance(value, str):
            continue
        value = value.lower()
        if awning and value in ("out", "in"):
            return value == "in"
        if value in OPEN_STATES:
            return False
        if value in CLOSED_STATES:
            return True
    return None


def position(device: dict[str, Any]) -> Optional[int]:
    """A 0-100 position if the device reports one (100 = fully open)."""
    states = device.get("states") or {}
    if not isinstance(states, dict):
        return None
    for name in ("position", "level", "percent"):
        value = states.get(name)
        if isinstance(value, dict):
            value = value.get("value")
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        return max(0, min(100, round(number)))
    return None


def devices_from(payload: Any) -> list[dict[str, Any]]:
    """The device list from a GET /device response, whatever its wrapping."""
    if isinstance(payload, dict):
        for key in ("devices", "data", "items"):
            if isinstance(payload.get(key), list):
                payload = payload[key]
                break
        else:
            payload = list(payload.values()) if all(isinstance(v, dict) for v in payload.values()) else []
    if not isinstance(payload, list):
        return []
    return [d for d in payload if isinstance(d, dict) and d.get("id") is not None]
