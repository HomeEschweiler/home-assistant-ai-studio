import json
from typing import Any
import httpx

class AIProvider:
    def __init__(self, db):
        self.db = db

    async def complete(self, user_message: str, context: dict[str, Any]) -> str:
        settings = self.db.get_settings()
        api_key = self.db.secret("api_key")
        if not api_key:
            return json.dumps({"summary": "Kein KI-Anbieter konfiguriert.", "questions": ["Bitte hinterlege unter Einstellungen einen KI-Anbieter und API-Key."], "automation": None}, ensure_ascii=False)
        provider = settings.get("provider", "openai")
        endpoint = settings.get("endpoint") or ("https://api.anthropic.com/v1/messages" if provider == "anthropic" else "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions" if provider == "gemini" else "http://host.docker.internal:11434/v1/chat/completions" if provider == "ollama" else "https://api.openai.com/v1/chat/completions")
        system = "Du bist Home Assistant AI Studio. Nutze ausschließlich die bereitgestellten Daten. Erfinde keine Entity-IDs. Liefere bei Automationswünschen JSON mit summary, questions und automation. automation muss eine Home-Assistant-Automation als JSON-Struktur sein. Wenn Daten fehlen, stelle questions statt zu raten. Schreibe auf Deutsch."
        payload = {"model": settings.get("model", "gpt-4o-mini"), "messages": [{"role": "system", "content": system}, {"role": "user", "content": user_message + "\n\nKontext:\n" + json.dumps(context, ensure_ascii=False)[:50000]}], "max_tokens": settings.get("max_tokens", 1200), "temperature": 0.1}
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(endpoint, headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}, json=payload)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

