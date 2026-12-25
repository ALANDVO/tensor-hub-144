"""Minimal httpx-based tests for dsh-go FastAPI backend."""

import httpx
import json
import pytest

BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture(scope="session")
def client():
    """Start the app once for the whole test session."""
    import subprocess
    import time
    proc = subprocess.Popen(
        ["/var/lib/alan-portfolio/builders/alan/.local/bin/uvicorn", "dsh_hub.main:app",
         "--host", "127.0.0.1", "--port", "8000"],
        cwd="/var/lib/alan-portfolio/workspaces/alan/tensor-hub-144",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(3)  # wait for startup
    yield httpx.Client(base_url=BASE_URL)
    proc.terminate()
    proc.wait()


def test_create_session(client: httpx.Client):
    resp = client.post("/sessions")
    assert resp.status_code == 201
    data = resp.json()
    assert "id" in data
    assert "timestamp" in data
    assert data["state"] == "active"


def test_list_sessions(client: httpx.Client):
    # Ensure at least one session exists
    client.post("/sessions")
    resp = client.get("/sessions")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_delete_session(client: httpx.Client):
    # Create then delete
    create_resp = client.post("/sessions")
    session_id = create_resp.json()["id"]
    delete_resp = client.delete(f"/sessions/{session_id}")
    assert delete_resp.status_code == 200
    data = delete_resp.json()
    assert data["deleted"] == session_id


def test_delete_nonexistent_session(client: httpx.Client):
    resp = client.delete("/sessions/nonexistent-id")
    assert resp.status_code == 404
