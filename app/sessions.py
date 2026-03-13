import uuid
import time
from datetime import datetime
from typing import List, Dict

from app import db as _db

# In-memory fallback store: {session_id: {"messages": [...], "last_active": ts}}
_sessions: Dict[str, dict] = {}
SESSION_TTL = 3600  # 1 hour

def create_session_id() -> str:
    date_prefix = datetime.now().strftime("%Y%m%d")
    return f"{date_prefix}-{uuid.uuid4()}"

def _cleanup_old_sessions():
    now = time.time()
    expired = [sid for sid, data in _sessions.items() if now - data["last_active"] > SESSION_TTL]
    for sid in expired:
        del _sessions[sid]

# ── Public API ─────────────────────────────────────────────────────────────────

def get_session(session_id: str) -> List[dict]:
    result = _db.db_get_session(session_id)
    if result is not None:
        return result
    # Memory fallback
    _cleanup_old_sessions()
    session = _sessions.get(session_id)
    return session["messages"].copy() if session else []

def save_session(session_id: str, messages: List[dict]):
    now = time.time()
    _db.db_save_session(session_id, messages, now)
    if not _db.is_connected():
        _sessions[session_id] = {"messages": messages, "last_active": now}

def get_sessions_metadata() -> Dict[str, dict]:
    result = _db.db_get_sessions_metadata()
    if result is not None:
        return result
    _cleanup_old_sessions()
    return {
        sid: {
            "message_count": len(data["messages"]),
            "last_active": data["last_active"]
        }
        for sid, data in _sessions.items()
    }

def delete_session(session_id: str):
    _db.db_delete_session(session_id)
    _sessions.pop(session_id, None)

def clear_all_sessions():
    _db.db_clear_all_sessions()
    _sessions.clear()

def get_all_sessions() -> Dict[str, list]:
    meta = get_sessions_metadata()
    return {sid: [] for sid in meta}
