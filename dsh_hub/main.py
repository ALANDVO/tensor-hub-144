"""dsh-go FastAPI backend — session state HTTP API.

Endpoints:
  POST /sessions     — create a new session
  GET  /sessions     — list all sessions
  DELETE /sessions/{id}  — delete a session by ID
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from .state import archive_session, delete_session, load_state, list_sessions, new_session

app = FastAPI(title="dsh-go API", version="0.1.0")


@app.post("/sessions", response_model=dict, summary="Create a new session")
def create_session() -> JSONResponse:
    """Create a new session record and persist it."""
    record = new_session()
    return JSONResponse(content=record, status_code=201)


@app.get("/sessions", response_model=list, summary="List all sessions")
def list_sessions_endpoint() -> JSONResponse:
    """Return all session records stored on disk."""
    state = load_state()
    return JSONResponse(content=list_sessions(state))


@app.delete("/sessions/{session_id}", summary="Delete a session by ID")
def delete_session_endpoint(session_id: str) -> JSONResponse:
    """Remove the session with the given ID."""
    ok = delete_session(session_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    return JSONResponse(content={"deleted": session_id})
