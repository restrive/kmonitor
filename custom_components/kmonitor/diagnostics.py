from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    data: dict[str, Any] = {}
    debug = hass.data.get(DOMAIN, {}).get("debug")
    if debug is not None and hasattr(debug, "_events"):
        # Return last N events as diagnostics payload
        data["events"] = getattr(debug, "_events", [])[-500:]
    data["entry"] = {
        "title": entry.title,
        "data": entry.data,
        "options": entry.options,
        "unique_id": entry.unique_id,
    }
    return data


