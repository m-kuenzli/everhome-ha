"""The everHome integration: shutters and awnings from the everHome cloud."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow

from .api import EverHomeApi
from .coordinator import EverHomeCoordinator

PLATFORMS = [Platform.COVER]

type EverHomeConfigEntry = ConfigEntry[EverHomeCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: EverHomeConfigEntry) -> bool:
    """Log in with the stored token and load the devices."""
    implementation = await config_entry_oauth2_flow.async_get_config_entry_implementation(hass, entry)
    session = config_entry_oauth2_flow.OAuth2Session(hass, entry, implementation)
    coordinator = EverHomeCoordinator(hass, entry, EverHomeApi(session))
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: EverHomeConfigEntry) -> bool:
    """Remove the entities."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
