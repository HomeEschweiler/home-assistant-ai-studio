"""Config flow for Home Assistant AI Studio."""

from __future__ import annotations

from homeassistant import config_entries

from . import DOMAIN


class AIStudioConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up AI Studio from the UI."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        return self.async_create_entry(title="AI Studio", data={})
