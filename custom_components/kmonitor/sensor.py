from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

SCAN_INTERVAL = timedelta(seconds=60)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    address = entry.data.get(CONF_ADDRESS)
    async_add_entities([KmonitorVoltagePlaceholder(hass, address)])


class KmonitorVoltagePlaceholder(SensorEntity):
    _attr_name = "Kmonitor Voltage (placeholder)"
    _attr_native_unit_of_measurement = "V"
    _attr_icon = "mdi:car-battery"

    def __init__(self, hass: HomeAssistant, address: str | None) -> None:
        self._hass = hass
        self._address = address
        self._attr_unique_id = f"kmonitor_voltage_{address or 'unknown'}"

    @property
    def device_info(self) -> DeviceInfo | None:
        if not self._address:
            return None
        return DeviceInfo(
            identifiers={(DOMAIN, self._address)},
            name=f"Kmonitor {self._address}",
            manufacturer="Konnwei",
            model="BK-series",
        )

    async def async_update(self) -> None:
        # Placeholder: when GATT UUIDs are known, set voltage here. For now keep None.
        return


