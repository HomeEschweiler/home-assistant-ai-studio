from backend.db import Database

def test_settings_and_chat(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    db.save_settings({"provider": "ollama", "api_key": "secret"})
    assert db.get_settings()["api_key_configured"] is True
    assert db.secret("api_key") == "secret"
    db.add_chat("user", "Hallo")
    assert db.chat()[0]["content"] == "Hallo"

