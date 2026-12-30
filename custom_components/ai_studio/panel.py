"""Sidebar panel registration for AI Studio."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from . import DOMAIN


async def async_register_panel(hass: HomeAssistant) -> None:
    www_path = Path(__file__).parent / "www"
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/ai-studio-static", str(www_path), False)]
    )
    await panel_custom.async_register_panel(
        hass,
        webcomponent_name="ai-studio-panel",
        frontend_url_path="ai-studio",
        module_url="/ai-studio-static/panel.js",
        sidebar_title="AI Studio",
        sidebar_icon="mdi:robot-outline",
        require_admin=False,
        config={},
        config_panel_domain=DOMAIN,
    )
