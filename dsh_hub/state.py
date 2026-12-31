"""Minimal JSON session state store for dsh-go.

Mirrors dsh-go's ~/.dsh/storages/workspace.json structure.
State file: ~/.dsh/storage/sessions.json
"""

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


STATE_DIR = os.path.expanduser("~/.dsh/storage")
STATE_FILE = os.path.join(STATE_DIR, "sessions.json")


def _ensure_dir() -> None:
    os.makedirs(STATE_DIR, exist_ok=True)


def _default_state() -> Dict[str, Any]:
    return {"sessions": [], "archived_session_ids": []}


def load_state() -> Dict[str, Any]:
    """Load state from disk; return defaults if missing/corrupt."""
    _ensure_dir()
    if not os.path.isfile(STATE_FILE):
        _write_state(_default_state())
        return _default_state()
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Ensure required keys exist
        if "sessions" not in data:
            data["sessions"] = []
        if "archived_session_ids" not in data:
            data["archived_session_ids"] = []
        return data
    except (json.JSONDecodeError, OSError):
        _write_state(_default_state())
        return _default_state()


def save_state(state: Dict[str, Any]) -> None:
    """Persist state to disk atomically."""
    _ensure_dir()
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, STATE_FILE)


def _write_state(state: Dict[str, Any]) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def new_session(state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create a new session record and append to state."""
    if state is None:
        state = load_state()
    sid = str(uuid.uuid4())
    record = {
        "id": sid,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "state": "active",
    }
    state["sessions"].append(record)
    save_state(state)
    return record


def list_sessions(state: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Return all session records."""
    if state is None:
        state = load_state()
    return list(state.get("sessions", []))


def archive_session(session_id: str, state: Optional[Dict[str, Any]] = None) -> bool:
    """Move a session from active to archived by ID."""
    if state is None:
        state = load_state()
    sessions = state.setdefault("sessions", [])
    for rec in sessions:
        if rec["id"] == session_id:
            rec["state"] = "archived"
            if session_id not in state.setdefault("archived_session_ids", []):
                state.setdefault("archived_session_ids", []).append(session_id)
            save_state(state)
            return True
    return False


def delete_session(session_id: str, state: Optional[Dict[str, Any]] = None) -> bool:
    """Remove a session record entirely."""
    if state is None:
        state = load_state()
    sessions = state.setdefault("sessions", [])
    before = len(sessions)
    state["sessions"] = [r for r in sessions if r["id"] != session_id]
    if len(state["sessions"]) < before:
        save_state(state)
        return True
    return False
