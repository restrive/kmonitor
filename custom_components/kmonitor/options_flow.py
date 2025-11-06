from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant

from .const import DOMAIN, STORAGE_MAX_EVENTS


class KmonitorOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self.config_entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            return self.async_create_entry(title="Options", data=user_input)

        opts = self.config_entry.options
        schema = vol.Schema(
            {
                vol.Optional("verbose_debug", default=opts.get("verbose_debug", True)): bool,
                vol.Optional("capture_payloads", default=opts.get("capture_payloads", True)): bool,
                vol.Optional("max_events", default=opts.get("max_events", STORAGE_MAX_EVENTS)): int,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)


async def async_get_options_flow(config_entry: config_entries.ConfigEntry):
    return KmonitorOptionsFlow(config_entry)


