from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .ai import AIProvider
from .db import Database
from .ha import HomeAssistantClient, HomeAssistantError
from .models import ChatIn, InstallIn, SettingsIn
from .validator import inspect, parse_yaml

app = FastAPI(title="Home Assistant AI Studio", version="0.1.0")
db = Database()
ha = HomeAssistantClient()
ai = AIProvider(db)
cache: dict[str, Any] = {"snapshot": None, "synced_at": None}
frontend = Path(__file__).parent.parent / "frontend"
app.mount("/assets", StaticFiles(directory=frontend), name="assets")

@app.get("/")
async def index():
    return FileResponse(frontend / "index.html")

@app.get("/api/status")
async def status():
    snap = cache.get("snapshot") or {}
    states = snap.get("states", [])
    devices = snap.get("device_registry", [])
    if isinstance(devices, dict):
        devices = devices.get("data", [])
    return {"ha_configured": ha.configured, "ha_connected": bool(snap), "offline_mode": not ha.configured, "entity_count": len(states), "device_count": len(devices), "last_sync": cache.get("synced_at"), "settings": db.get_settings()}

@app.get("/api/settings")
async def get_settings():
    return db.get_settings()

@app.post("/api/settings")
async def save_settings(settings: SettingsIn):
    data = settings.model_dump(exclude_none=True)
    db.save_settings(data)
    db.audit("settings.updated", {key: value for key, value in data.items() if key != "api_key"})
    return {"ok": True, "settings": db.get_settings()}

@app.post("/api/sync")
async def sync():
    if not ha.configured:
        return {"ok": True, "offline": True, "message": "Offline-Modus: Kein Home-Assistant-Token hinterlegt. Es wurde kein Verbindungsversuch gestartet.", "counts": {"entities": 0}}
    try:
        snapshot = await ha.snapshot()
    except Exception as exc:
        raise HTTPException(503, str(exc)) from exc
    cache["snapshot"] = snapshot
    cache["synced_at"] = datetime.now(timezone.utc).isoformat()
    return {"ok": True, "last_sync": cache["synced_at"], "counts": {"entities": len(snapshot.get("states", []))}}

@app.get("/api/devices")
async def devices():
    return cache.get("snapshot") or {"states": [], "device_registry": [], "entity_registry": [], "area_registry": [], "floor_registry": []}

@app.get("/api/automations")
async def automations():
    if not ha.configured:
        return []
    try:
        return await ha.list_automations()
    except HomeAssistantError as exc:
        raise HTTPException(503, str(exc)) from exc

@app.get("/api/chat")
async def chat():
    return db.chat()

@app.post("/api/chat")
async def chat_message(body: ChatIn):
    db.add_chat("user", body.message)
    snap = cache.get("snapshot") or {}
    context = {"entities": snap.get("states", []), "areas": snap.get("area_registry", []), "automations": await automations() if ha.configured else []}
    answer = await ai.complete(body.message, context)
    db.add_chat("assistant", answer)
    return {"answer": answer}

@app.post("/api/validate")
async def validate(body: dict[str, Any]):
    automation = body.get("automation") or parse_yaml(body.get("yaml", ""))
    known = {item["entity_id"] for item in (cache.get("snapshot") or {}).get("states", [])}
    result = inspect(automation, known)
    if result["valid"] and ha.configured:
        try:
            result["home_assistant_validation"] = await ha.validate(automation)
        except HomeAssistantError as exc:
            result["home_assistant_validation_error"] = str(exc)
    return result

@app.post("/api/install")
async def install(body: InstallIn):
    if body.confirmation != "INSTALLIEREN":
        raise HTTPException(400, "Explizite BestÃ¤tigung INSTALLIEREN erforderlich")
    known = {item["entity_id"] for item in (cache.get("snapshot") or {}).get("states", [])}
    result = inspect(body.automation, known)
    if not result["valid"]:
        raise HTTPException(400, {"message": "Unbekannte Entity-ID(s)", "validation": result})
    if not ha.configured:
        raise HTTPException(503, "Home Assistant ist nicht verbunden")
    try:
        current = await ha.list_automations()
        db.backup(body.alias, current)
        db.audit("automation.install.requested", {"alias": body.alias, "validation": result})
        installed = await ha.install_automation(body.alias, body.automation)
        db.audit("automation.installed", {"alias": body.alias})
        return {"ok": True, "result": installed, "backup_created": True}
    except HomeAssistantError as exc:
        db.audit("automation.install.failed", {"alias": body.alias, "error": str(exc)})
        raise HTTPException(502, str(exc)) from exc
