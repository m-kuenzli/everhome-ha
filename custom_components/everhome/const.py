"""Constants for the everHome integration."""

DOMAIN = "everhome"

API_BASE = "https://everhome.cloud"
OAUTH2_AUTHORIZE = "https://everhome.cloud/oauth2/authorize"
OAUTH2_TOKEN = "https://everhome.cloud/oauth2/token"

# How often the device list is fetched. Radio shutters report little, so this mostly
# picks up changes made with the remote or the everHome app.
SCAN_INTERVAL_SECONDS = 30
