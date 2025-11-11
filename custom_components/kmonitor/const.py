DOMAIN = "kmonitor"
PLATFORMS: list[str] = ["sensor"]

# Debug storage
STORAGE_KEY = "kmonitor_debug"
STORAGE_VERSION = 1
STORAGE_MAX_EVENTS = 500

# Candidate name fragments seen for BK-series
BK_CANDIDATE_NAMES = [
    "BK300",
    "BKMONITOR",
    "KONNWEI",
    "BK-",
    "KW_APP",  # Actual device name discovered from logs (2025-11-11)
]

# GATT Service/Characteristic UUIDs (discovered from nRF Connect logs 2025-11-11)
# Device: Konnwei BK300 (KW_APP), MAC: B3:00:68:47:80:D7
BK_SERVICE_UUID = "0000fff0-0000-1000-8000-00805f9b34fb"
BK_NOTIFY_CHAR_UUID = "0000fff1-0000-1000-8000-00805f9b34fb"  # Notification characteristic (data stream)
BK_WRITE_CHAR_UUID = "0000fff2-0000-1000-8000-00805f9b34fb"  # Write/Read/Notify characteristic (control)

# Advertisement filter
# Device advertises 16-bit service UUID 0xFFF0 in advertisements
BK_ADVERTISED_SERVICE_UUID = 0xFFF0


