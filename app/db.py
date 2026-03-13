import json
import threading
from typing import List, Dict, Optional

_conn = None
_lock = threading.Lock()

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id TEXT PRIMARY KEY,
    messages    JSONB NOT NULL DEFAULT '[]',
    last_active DOUBLE PRECISION NOT NULL
);
"""

def _get_psycopg2():
    """Lazy import psycopg2 only when needed (avoids hang at startup)."""
    try:
        import psycopg2
        import psycopg2.extras
        return psycopg2
    except ImportError:
        return None

def _build_dsn(cfg: dict) -> str:
    return (
        f"host={cfg['host']} port={cfg['port']} "
        f"dbname={cfg['name']} user={cfg['user']} "
        f"password={cfg['password']} connect_timeout=5"
    )

def connect(cfg: dict) -> bool:
    """Connect to PostgreSQL and create table. Returns True on success."""
    global _conn
    psycopg2 = _get_psycopg2()
    if not psycopg2:
        return False
    with _lock:
        try:
            if _conn and not _conn.closed:
                _conn.close()
            _conn = psycopg2.connect(_build_dsn(cfg))
            _conn.autocommit = True
            with _conn.cursor() as cur:
                cur.execute(CREATE_TABLE_SQL)
            return True
        except Exception as e:
            print(f"[db] connect error: {e}")
            _conn = None
            return False

def disconnect():
    global _conn
    with _lock:
        if _conn and not _conn.closed:
            _conn.close()
        _conn = None

def is_connected() -> bool:
    if _conn is None or _conn.closed:
        return False
    try:
        _conn.cursor().execute("SELECT 1")
        return True
    except Exception:
        return False

def test_connection(cfg: dict) -> dict:
    """Test credentials without persisting the connection."""
    psycopg2 = _get_psycopg2()
    if not psycopg2:
        return {"ok": False, "error": "psycopg2 is not installed"}
    try:
        conn = psycopg2.connect(_build_dsn(cfg))
        conn.close()
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

# ── CRUD ──────────────────────────────────────────────────────────────────────

def db_get_session(session_id: str) -> Optional[List[dict]]:
    if not is_connected():
        return None
    psycopg2 = _get_psycopg2()
    try:
        with _conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                "SELECT messages FROM chat_sessions WHERE session_id = %s",
                (session_id,)
            )
            row = cur.fetchone()
            if row:
                msgs = row["messages"]
                return msgs if isinstance(msgs, list) else json.loads(msgs)
            return []
    except Exception as e:
        print(f"[db] get_session error: {e}")
        return None

def db_save_session(session_id: str, messages: List[dict], last_active: float):
    if not is_connected():
        return
    try:
        with _conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO chat_sessions (session_id, messages, last_active)
                VALUES (%s, %s, %s)
                ON CONFLICT (session_id) DO UPDATE
                    SET messages = EXCLUDED.messages,
                        last_active = EXCLUDED.last_active
                """,
                (session_id, json.dumps(messages), last_active)
            )
    except Exception as e:
        print(f"[db] save_session error: {e}")

def db_delete_session(session_id: str):
    if not is_connected():
        return
    try:
        with _conn.cursor() as cur:
            cur.execute(
                "DELETE FROM chat_sessions WHERE session_id = %s", (session_id,)
            )
    except Exception as e:
        print(f"[db] delete_session error: {e}")

def db_clear_all_sessions():
    if not is_connected():
        return
    try:
        with _conn.cursor() as cur:
            cur.execute("DELETE FROM chat_sessions")
    except Exception as e:
        print(f"[db] clear_all error: {e}")

def db_get_sessions_metadata() -> Optional[Dict[str, dict]]:
    if not is_connected():
        return None
    psycopg2 = _get_psycopg2()
    try:
        with _conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                "SELECT session_id, jsonb_array_length(messages) AS msg_count, "
                "last_active FROM chat_sessions"
            )
            return {
                row["session_id"]: {
                    "message_count": row["msg_count"] or 0,
                    "last_active": row["last_active"]
                }
                for row in cur.fetchall()
            }
    except Exception as e:
        print(f"[db] get_metadata error: {e}")
        return None
