import json
import os
from pathlib import Path

CONFIG_FILE = Path(__file__).resolve().parent.parent / "config.json"
DB_CONFIG_FILE = Path(__file__).resolve().parent.parent / "db_config.json"

DEFAULT_CONFIG = {
    "system_prompt": "You are a helpful virtual assistant. Be friendly, concise, and professional. Answer questions accurately and offer to help with follow-up questions.",
    "bot_name": "Assistant",
    "welcome_message": "Hello! How can I help you today?",
    "max_history": 20,
    "model": "gemini-2.5-flash",
    "max_tokens": 1024,
    "admin_password": "changeme123",
    "provider": "google",
    "api_key": "",
    "host": "https://generativelanguage.googleapis.com",
    "server_url": "https://app.eastwaresolutions.com"
}

DEFAULT_DB_CONFIG = {
    "enabled": False,
    "host": "localhost",
    "port": 5432,
    "name": "",
    "user": "",
    "password": ""
}

def load_config() -> dict:
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r") as f:
            saved = json.load(f)
            return {**DEFAULT_CONFIG, **saved}
    return DEFAULT_CONFIG.copy()

def save_config(config: dict) -> None:
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)

def load_db_config() -> dict:
    if DB_CONFIG_FILE.exists():
        with open(DB_CONFIG_FILE, "r") as f:
            saved = json.load(f)
            return {**DEFAULT_DB_CONFIG, **saved}
    return DEFAULT_DB_CONFIG.copy()

def save_db_config(cfg: dict) -> None:
    with open(DB_CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)

def get_system_prompt() -> str:
    return load_config()["system_prompt"]
