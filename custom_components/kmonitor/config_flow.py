from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.const import CONF_ADDRESS, CONF_NAME
from homeassistant.core import HomeAssistant

from .const import DOMAIN, BK_CANDIDATE_NAMES


def _is_candidate(name: str | None) -> bool:
    if not name:
        return False
    upper = name.upper()
    return any(frag in upper for frag in BK_CANDIDATE_NAMES)


class KmonitorConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            address = user_input.get(CONF_ADDRESS)
            name = user_input.get(CONF_NAME) or address
            await self.async_set_unique_id(address)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=name or "Kmonitor", data={CONF_ADDRESS: address, CONF_NAME: name})

        # Suggest discovered devices matching candidate names
        discovered: list[tuple[str, str]] = []
        for dev in bluetooth.async_discovered_service_info(self.hass):
            if _is_candidate(dev.name):
                discovered.append((dev.address, dev.name or dev.address))
        discovered = list({addr: nm for addr, nm in discovered}.items())

        schema = vol.Schema(
            {
                vol.Optional(CONF_ADDRESS): str,
                vol.Optional(CONF_NAME): str,
            }
        )
        placeholders = {}
        if discovered:
            # Provide a hint via description_placeholders
            placeholders["candidates"] = ", ".join(nm for _, nm in discovered[:5])
        return self.async_show_form(step_id="user", data_schema=schema, description_placeholders=placeholders)


