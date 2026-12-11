"""A thin client for the everHome cloud API on top of Home Assistant's OAuth2 session."""

from __future__ import annotations

from typing import Any

from aiohttp import ClientResponseError

from homeassistant.helpers import config_entry_oauth2_flow

from .const import API_BASE
from .logic import devices_from


class EverHomeApi:
    """Lists devices and sends actions. The session refreshes the token by itself."""

    def __init__(self, session: config_entry_oauth2_flow.OAuth2Session) -> None:
        self._session = session

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        await self._session.async_ensure_token_valid()
        response = await self._session.async_request(method, f"{API_BASE}{path}", **kwargs)
        response.raise_for_status()
        if response.content_type == "application/json":
            return await response.json()
        return await response.text()

    async def devices(self) -> list[dict[str, Any]]:
        """All devices of the account."""
        return devices_from(await self._request("GET", "/device"))

    async def execute(self, device_id: int | str, action: str) -> None:
        """Run one of the device's actions, e.g. 'up'."""
        await self._request("POST", f"/device/{device_id}/execute", json={"action": action})


__all__ = ["EverHomeApi", "ClientResponseError"]
