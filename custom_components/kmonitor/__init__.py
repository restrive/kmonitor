from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import (
    BluetoothChange,
    BluetoothScanningMode,
    BluetoothServiceInfoBleak,
)

from .const import DOMAIN, PLATFORMS, STORAGE_KEY, STORAGE_VERSION, STORAGE_MAX_EVENTS, BK_CANDIDATE_NAMES


class DebugStore:
    def __init__(self, hass: HomeAssistant) -> None:
        self._store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._events: list[dict[str, Any]] = []

    async def async_load(self) -> None:
        data = await self._store.async_load()
        if isinstance(data, list):
            self._events = data[-STORAGE_MAX_EVENTS:]

    async def async_log(self, event: dict[str, Any]) -> None:
        event["ts"] = datetime.utcnow().isoformat() + "Z"
        self._events.append(event)
        if len(self._events) > STORAGE_MAX_EVENTS:
            self._events = self._events[-STORAGE_MAX_EVENTS:]
        await self._store.async_save(self._events)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    hass.data.setdefault(DOMAIN, {})
    # Global discovery notifier (pre-setup) to alert when a candidate is seen
    notified: set[str] = set()
    hass.data[DOMAIN]["_notified"] = notified

    @callback
    def _discovery_callback(service_info: BluetoothServiceInfoBleak, change: BluetoothChange) -> None:
        name = (service_info.name or "").upper()
        matched = any(frag in name for frag in BK_CANDIDATE_NAMES)
        if not matched:
            return
        address = service_info.address
        # Skip if already configured
        for entry in hass.config_entries.async_entries(DOMAIN):
            if entry.data.get(CONF_ADDRESS) == address:
                return
        if address in notified:
            return
        notified.add(address)
        # Raise a persistent notification advising setup
        message = (
            f"Kmonitor discovered device {service_info.name or address} (RSSI {service_info.rssi}).\n\n"
            "Go to Settings → Devices & Services → Add Integration → Kmonitor to set it up."
        )
        hass.async_create_task(
            hass.services.async_call(
                "persistent_notification",
                "create",
                {"title": "Kmonitor device discovered", "message": message},
            )
        )

    unsub = bluetooth.async_register_callback(
        hass,
        _discovery_callback,
        bluetooth.BluetoothCallbackMatcher(connectable=False),
        BluetoothScanningMode.ACTIVE,
    )
    hass.data[DOMAIN]["_unsub_discovery"] = unsub
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})
    debug = DebugStore(hass)
    await debug.async_load()
    hass.data[DOMAIN]["debug"] = debug

    address = entry.data.get(CONF_ADDRESS)
    options = entry.options or {}
    verbose_debug: bool = options.get("verbose_debug", True)
    capture_payloads: bool = options.get("capture_payloads", True)
    max_events: int = int(options.get("max_events", STORAGE_MAX_EVENTS))
    # Optionally adjust ring buffer size per options
    if max_events > 0:
        hass.data[DOMAIN]["_max_events"] = max_events

    @callback
    def _bt_callback(service_info: BluetoothServiceInfoBleak, change: BluetoothChange) -> None:
        name = (service_info.name or "").upper()
        matched = False
        for frag in BK_CANDIDATE_NAMES:
            if frag in name:
                matched = True
                break
        if address and service_info.address != address:
            matched = False
        # Always log discovery attempts for troubleshooting
        advert: dict[str, Any] = {
            "manufacturer_data_len": len(service_info.manufacturer_data) if service_info.manufacturer_data else 0,
            "service_uuids": list(service_info.service_uuids or []),
        }
        if capture_payloads:
            # Capture manufacturer data and service data payloads as hex (truncated)
            mfd: dict[str, str] = {}
            if getattr(service_info, "manufacturer_data", None):
                for k, v in service_info.manufacturer_data.items():
                    mfd[str(k)] = v.hex()[:2048]
            sdata: dict[str, str] = {}
            if getattr(service_info, "service_data", None):
                for k, v in service_info.service_data.items():
                    sdata[str(k)] = v.hex()[:2048]
            advert["manufacturer_data"] = mfd
            advert["service_data"] = sdata

        payload: dict[str, Any] = {
            "event": "bt_advertisement",
            "change": change,
            "address": service_info.address,
            "name": service_info.name,
            "rssi": service_info.rssi,
            "source": service_info.source,
            "tx_power": getattr(service_info, "tx_power", None),
            "advertisement": advert,
            "matched": matched,
        }
        if verbose_debug:
            payload["details"] = {
                "connectable": getattr(service_info, "connectable", None),
                "manufacturer": list((service_info.manufacturer_data or {}).keys()) if getattr(service_info, "manufacturer_data", None) else [],
            }
        hass.create_task(debug.async_log(payload))

    async def _async_export_debug(call):
        # Export current debug events to a JSON file under config directory
        import json
        path = hass.config.path("kmonitor_debug_export.json")
        events = getattr(debug, "_events", [])
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"events": events}, f, ensure_ascii=False, indent=2)
        await debug.async_log({"event": "export_debug", "path": path, "count": len(events)})

    entry.async_on_unload(
        bluetooth.async_register_callback(
            hass,
            _bt_callback,
            bluetooth.BluetoothCallbackMatcher(
                address=address,
                connectable=False,
            ),
            BluetoothScanningMode.ACTIVE,
        )
    )

    # Register service for manual debug dump
    hass.services.async_register(DOMAIN, "dump_debug", _async_export_debug)

    await hass.config_entries.async_forward_entry_setups(entry, [Platform.SENSOR])
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, [Platform.SENSOR])
    return unload_ok


