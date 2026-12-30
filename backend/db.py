import json
import os
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(os.getenv("DATA_DIR", "/data")) / "ai_studio.sqlite3"

class Database:
    def __init__(self, path: Path = DB_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS chat (id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS backups (id INTEGER PRIMARY KEY AUTOINCREMENT, alias TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL, detail TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
        self.conn.commit()

    def get_settings(self) -> dict[str, Any]:
        data = {r["key"]: json.loads(r["value"]) for r in self.conn.execute("SELECT key,value FROM settings")}
        if "api_key" in data:
            data["api_key_configured"] = bool(data.pop("api_key"))
        return data

    def save_settings(self, data: dict[str, Any]) -> None:
        for key, value in data.items():
            if key == "api_key" and not value:
                continue
            self.conn.execute("INSERT OR REPLACE INTO settings(key,value) VALUES (?,?)", (key, json.dumps(value)))
        self.conn.commit()

    def secret(self, key: str) -> str | None:
        row = self.conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else None

    def add_chat(self, role: str, content: str) -> None:
        self.conn.execute("INSERT INTO chat(role,content) VALUES (?,?)", (role, content))
        self.conn.commit()

    def chat(self, limit: int = 30) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT role,content,created_at FROM chat ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in reversed(rows)]

    def backup(self, alias: str, content: Any) -> None:
        self.conn.execute("INSERT INTO backups(alias,content) VALUES (?,?)", (alias, json.dumps(content)))
        self.conn.commit()

    def audit(self, action: str, detail: Any) -> None:
        self.conn.execute("INSERT INTO audit(action,detail) VALUES (?,?)", (action, json.dumps(detail, ensure_ascii=False)))
        self.conn.commit()

