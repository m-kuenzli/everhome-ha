"""Fetches all everHome devices on a timer and shares them with the entities."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from aiohttp import ClientError, ClientResponseError

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import EverHomeApi
from .const import DOMAIN, SCAN_INTERVAL_SECONDS

_LOGGER = logging.getLogger(__name__)


class EverHomeCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Holds the latest device list, keyed by device id."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: EverHomeApi) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
        )
        self.api = api

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        try:
            devices = await self.api.devices()
        except ClientResponseError as err:
            if err.status in (401, 403):
                raise ConfigEntryAuthFailed("everHome refused the login") from err
            raise UpdateFailed(f"everHome answered {err.status}") from err
        except ClientError as err:
            raise UpdateFailed(f"everHome cannot be reached: {err}") from err
        return {str(d["id"]): d for d in devices}
