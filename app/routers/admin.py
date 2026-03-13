from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
import secrets
from app.config import load_config, save_config, load_db_config, save_db_config
from app.sessions import get_sessions_metadata, delete_session, clear_all_sessions
from app import db as _db

router = APIRouter()

def verify_token(x_admin_password: Optional[str] = Header(None)):
    config = load_config()
    correct = config.get("admin_password", "changeme123")
    if not x_admin_password or not secrets.compare_digest(x_admin_password, correct):
        raise HTTPException(status_code=401, detail="Unauthorized")

class ConfigUpdate(BaseModel):
    system_prompt: str
    bot_name: str
    welcome_message: str
    max_history: int
    max_tokens: int
    model: Optional[str] = None
    admin_password: Optional[str] = None
    server_url: Optional[str] = None

class DbConfigUpdate(BaseModel):
    enabled: bool
    host: str
    port: int
    name: str
    user: str
    password: str

class AiConfigUpdate(BaseModel):
    provider: str
    api_key: str
    host: str
    model: str

class LoginRequest(BaseModel):
    password: str

@router.post("/login")
async def login(req: LoginRequest):
    """Verify password and return success"""
    config = load_config()
    correct = config.get("admin_password", "changeme123")
    if not secrets.compare_digest(req.password, correct):
        raise HTTPException(status_code=401, detail="Invalid password")
    return {"success": True}

@router.get("/config")
async def get_config(x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    config = load_config()
    return {k: v for k, v in config.items() if k != "admin_password"}

@router.post("/config")
async def update_config(update: ConfigUpdate, x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    config = load_config()
    config["system_prompt"] = update.system_prompt
    config["bot_name"] = update.bot_name
    config["welcome_message"] = update.welcome_message
    config["max_history"] = update.max_history
    config["max_tokens"] = update.max_tokens
    if update.model:
        config["model"] = update.model
    if update.admin_password:
        config["admin_password"] = update.admin_password
    if update.server_url is not None:
        config["server_url"] = update.server_url
    save_config(config)
    return {"message": "Configuration saved successfully"}

@router.get("/stats")
async def get_stats(x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    sessions = get_sessions_metadata()
    return {
        "active_sessions": len(sessions),
        "total_messages": sum(s["message_count"] for s in sessions.values())
    }

@router.get("/sessions")
async def list_sessions(x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    return get_sessions_metadata()

@router.delete("/session/{session_id}")
async def admin_clear_session(session_id: str, x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    delete_session(session_id)
    return {"message": "Session deleted"}

@router.delete("/sessions")
async def admin_clear_all_sessions(x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    clear_all_sessions()
    return {"message": "All sessions cleared"}

@router.get("/db/config")
async def get_db_config(x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    cfg = load_db_config()
    # Mask password in response
    return {**cfg, "password": "••••••••" if cfg.get("password") else ""}

@router.post("/db/config")
async def update_db_config(update: DbConfigUpdate, x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    cfg = load_db_config()
    new_cfg = {
        "enabled": update.enabled,
        "host": update.host,
        "port": update.port,
        "name": update.name,
        "user": update.user,
        # Keep existing password if masked placeholder sent
        "password": cfg["password"] if update.password == "••••••••" else update.password
    }
    save_db_config(new_cfg)
    # Apply immediately
    if new_cfg["enabled"] and new_cfg["host"] and new_cfg["name"]:
        ok = _db.connect(new_cfg)
        if not ok:
            return {"message": "Saved, but connection failed. Check credentials."}
    else:
        _db.disconnect()
    return {"message": "Database configuration saved"}

@router.post("/db/test")
async def test_db_connection(update: DbConfigUpdate, x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    cfg = load_db_config()
    test_cfg = {
        "host": update.host,
        "port": update.port,
        "name": update.name,
        "user": update.user,
        "password": cfg["password"] if update.password == "••••••••" else update.password
    }
    result = _db.test_connection(test_cfg)
    return result

@router.get("/db/status")
async def db_status(x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    return {"connected": _db.is_connected()}

@router.get("/ai/config")
async def get_ai_config(x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    config = load_config()
    return {
        "provider": config.get("provider", "google"),
        "api_key": "••••••••" if config.get("api_key") else "",
        "host": config.get("host", "https://generativelanguage.googleapis.com"),
        "model": config.get("model", "gemini-2.5-flash"),
    }

@router.post("/ai/config")
async def update_ai_config(update: AiConfigUpdate, x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    config = load_config()
    config["provider"] = update.provider
    config["host"] = update.host
    config["model"] = update.model
    if update.api_key != "••••••••":
        config["api_key"] = update.api_key
    save_config(config)
    from app.routers import chat as _chat
    _chat._reset_client()
    return {"message": "AI provider configuration saved"}

@router.post("/ai/test")
async def test_ai_connection(update: AiConfigUpdate, x_admin_password: Optional[str] = Header(None)):
    verify_token(x_admin_password)
    config = load_config()
    api_key = config.get("api_key", "") if update.api_key == "••••••••" else update.api_key
    try:
        import httpx
        if update.provider == "google":
            from google import genai
            client = genai.Client(api_key=api_key)
            list(client.models.list())
            return {"success": True, "message": "Connected to Google Gemini successfully"}
        elif update.provider == "anthropic":
            resp = httpx.post(
                f"{update.host.rstrip('/')}/v1/messages",
                headers={"x-api-key": api_key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"},
                json={"model": update.model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5},
                timeout=15
            )
            resp.raise_for_status()
            return {"success": True, "message": "Connected to Anthropic successfully"}
        else:
            resp = httpx.post(
                f"{update.host.rstrip('/')}/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": update.model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5},
                timeout=15
            )
            resp.raise_for_status()
            return {"success": True, "message": f"Connected successfully"}
    except Exception as e:
        return {"success": False, "message": str(e)}
