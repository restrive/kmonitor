# Kmonitor (HACS Integration)

A custom Home Assistant integration to detect and read Konnwei BK-series battery monitors (e.g., BK300) over Bluetooth, designed to work with Home Assistant's Bluetooth stack (including ESPHome Bluetooth Proxies). The integration emphasizes robust detection and persistent debug logging so issues can be triaged quickly.

Status: v0.1.0 (scaffold)

## Goals
- Discover BK-series devices via HA Bluetooth scanners (local adapters and ESPHome proxies)
- Persist detection details and errors for troubleshooting
- Prepare hooks for active GATT reading once UUIDs are confirmed

## Install (HACS - Custom Repository)
1. Add this repository to HACS as a Custom Repository (category: Integration)
2. Install “Kmonitor” and restart Home Assistant
3. Go to Settings → Devices & Services → Add Integration → Kmonitor, and select a discovered device or enter its MAC address

## Notes
- ESPHome Bluetooth Proxies are automatically leveraged by HA’s Bluetooth layer; detections will include the source adapter details in debug logs

## Roadmap
- Confirm BK300 UUIDs and implement notification subscription
- Map payloads to sensors (voltage, current, power, SoC, temperatures)
- Add diagnostics panel export and optional verbose traces toggle

---

## Debugging and Diagnostics
- All matching advertisements (from local adapters and ESPHome proxies) are logged with:
  - address, name, RSSI, source adapter, tx power
  - service UUIDs and manufacturer/service data payloads (hex, truncated)
- Use Diagnostics (Settings → System → Repairs → Three dots → Download Diagnostics) to export logs for this config entry.
- Or call the service `kmonitor.dump_debug` to write `kmonitor_debug_export.json` in your HA config directory.
- Options (Config Entry → Configure):
  - `verbose_debug`: include extra details (connectable, manufacturer keys)
  - `capture_payloads`: include payload hex dumps
  - `max_events`: debug ring buffer size

---

## HACS Publishing & Install Manual

### Repository structure (Integration)
- Root
  - `custom_components/kmonitor/` (integration code)
  - `hacs.json` (HACS metadata)
  - `README.md`
  - `.github/workflows/` (validation)

### HACS metadata
`hacs.json`:

```json
{
  "name": "Kmonitor",
  "render_readme": true
}
```

### Validation Workflows
Add these to `.github/workflows/` in your repo:

`hassfest.yml`:

```yaml
name: hassfest
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: home-assistant/actions/hassfest@main
```

`hacs.yml`:

```yaml
name: HACS Validation
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: hacs/action@main
        with:
          category: integration
```

### Make available in HACS
1. Start as a Custom Repository: In HACS → Integrations → three dots → Custom Repositories → add your repo URL, category `Integration`.
2. After stability, submit to default list: open a PR to `hacs/default` adding your repo to the Integration section and ensure validation badges are passing.

### Install via HACS
1. In HACS, search for `Kmonitor` and install
2. Restart Home Assistant
3. Settings → Devices & Services → Add Integration → Kmonitor → pick discovered BK device (or enter MAC)

### Energy Dashboard Guidance
If your sensors provide power, split charge/discharge and integrate to energy (e.g., create template sensors for positive/negative power and integrate each to energy for use in the Energy dashboard).


