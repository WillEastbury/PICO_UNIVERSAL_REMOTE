# WiFi and server configuration template for the Pico 2 W IR client.
# Copy this file to wifi_config.py, fill in your local values, then copy it to
# the Pico root as :wifi_config.py.

SSID = "your-wifi-ssid"
PASSWORD = "your-wifi-password"

STATIC_IP = "192.168.1.101"
STATIC_MASK = "255.255.255.0"
STATIC_GW = "192.168.1.1"
STATIC_DNS = "8.8.8.8"

SERVER_URL = "https://homeremote.example.com"

# Optional: pre-resolved IP for SERVER_URL. Leave as None to use UDP DNS.
SERVER_IP = None

# Alias used by client.py's DNS fallback.
DNS = STATIC_DNS

# Must match server/.env PICO_DEVICE_TOKEN.
DEVICE_TOKEN = "change-me-pico-token"

POLL_INTERVAL_MS = 200
IDLE_INTERVAL_MS = 1000
