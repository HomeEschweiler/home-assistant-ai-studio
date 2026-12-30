import asyncio
import json
import os
from typing import Any
import httpx
import websockets

class HomeAssistantError(RuntimeError):
    pass

class HomeAssistantClient:
    def __init__(self):
        self.base = os.getenv("HA_URL", "http://supervisor/core").rstrip("/")
        self.token = os.getenv("SUPERVISOR_TOKEN") or os.getenv("HA_TOKEN")

    @property
    def configured(self) -> bool:
        return bool(self.token)

    def headers(self) -> dict[str, str]:
        if not self.token:
            raise HomeAssistantError("Kein Home-Assistant-Token verfügbar")
        return {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}

    async def get(self, path: str) -> Any:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(f"{self.base}{path}", headers=self.headers())
        if response.status_code >= 400:
            raise HomeAssistantError(f"GET {path}: {response.status_code} {response.text[:300]}")
        return response.json()

    async def post(self, path: str, payload: Any) -> Any:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(f"{self.base}{path}", headers=self.headers(), json=payload)
        if response.status_code >= 400:
            raise HomeAssistantError(f"POST {path}: {response.status_code} {response.text[:500]}")
        return response.json() if response.content else {"success": True}

    async def ws(self, command: str, **payload: Any) -> Any:
        if not self.token:
            raise HomeAssistantError("Kein Home-Assistant-Token verfügbar")
        url = self.base.replace("https://", "wss://").replace("http://", "ws://") + "/api/websocket"
        async with websockets.connect(url, open_timeout=10, close_timeout=5) as socket:
            await socket.recv()
            await socket.send(json.dumps({"type": "auth", "access_token": self.token}))
            auth = json.loads(await socket.recv())
            if auth.get("type") != "auth_ok":
                raise HomeAssistantError("WebSocket-Authentifizierung fehlgeschlagen")
            await socket.send(json.dumps({"id": 1, "type": command, **payload}))
            result = json.loads(await socket.recv())
            if not result.get("success"):
                raise HomeAssistantError(result.get("error", {}).get("message", "WebSocket-Befehl fehlgeschlagen"))
            return result.get("result")

    async def snapshot(self) -> dict[str, Any]:
        states, config = await asyncio.gather(self.get("/api/states"), self.get("/api/config"))
        result: dict[str, Any] = {"states": states, "config": config}
        for command, key in [("config/entity_registry/list", "entity_registry"), ("config/device_registry/list", "device_registry"), ("config/area_registry/list", "area_registry"), ("config/floor_registry/list", "floor_registry")]:
            try:
                result[key] = await self.ws(command)
            except HomeAssistantError:
                result[key] = {"unavailable": True}
        return result

    async def validate(self, automation: dict[str, Any]) -> Any:
        return await self.ws("validate_config", triggers=automation.get("triggers", automation.get("trigger", [])), conditions=automation.get("conditions", automation.get("condition", [])), actions=automation.get("actions", automation.get("action", [])))

    async def list_automations(self) -> list[dict[str, Any]]:
        try:
            result = await self.ws("automation/config")
            return result or []
        except HomeAssistantError:
            states = await self.get("/api/states")
            return [item for item in states if item.get("entity_id", "").startswith("automation.")]

    async def install_automation(self, alias: str, automation: dict[str, Any]) -> Any:
        # Route used by the Home Assistant frontend automation editor.
        config_id = automation.get("id") or alias.lower().replace(" ", "_")
        return await self.post(f"/api/config/automation/config/{config_id}", automation)

