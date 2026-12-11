"""Tells Home Assistant where everHome's OAuth2 server lives."""

from homeassistant.components.application_credentials import AuthorizationServer
from homeassistant.core import HomeAssistant

from .const import OAUTH2_AUTHORIZE, OAUTH2_TOKEN


async def async_get_authorization_server(hass: HomeAssistant) -> AuthorizationServer:
    """Return everHome's authorize and token URLs."""
    return AuthorizationServer(authorize_url=OAUTH2_AUTHORIZE, token_url=OAUTH2_TOKEN)


async def async_get_description_placeholders(hass: HomeAssistant) -> dict[str, str]:
    """Text shown in the 'add credentials' dialog."""
    return {
        "developer_url": "https://everhome.cloud/de/entwickler/anwendungen",
        "redirect_url": "https://my.home-assistant.io/redirect/oauth",
    }
