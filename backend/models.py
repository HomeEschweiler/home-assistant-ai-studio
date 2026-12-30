from typing import Any, Literal
from pydantic import BaseModel, Field

class SettingsIn(BaseModel):
    provider: Literal["openai", "anthropic", "gemini", "ollama", "compatible"] = "openai"
    model: str = "gpt-4o-mini"
    endpoint: str | None = None
    api_key: str | None = None
    max_tokens: int = Field(default=1200, ge=128, le=16000)
    dry_run: bool = True

class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=12000)

class InstallIn(BaseModel):
    alias: str = Field(min_length=1, max_length=120)
    automation: dict[str, Any]
    confirmation: str

