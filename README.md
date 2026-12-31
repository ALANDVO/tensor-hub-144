# dsh-go — DeepSeek Harness Companion — Alan Vo

Current version: `1.1.0`.

> Work in progress. This checkpoint may be incomplete or fail tests. See PLAN.md and STATUS.md before use.


**TensorHub 144** — Minimal FastAPI backend + session state store.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn httpx
```

## Quickstart

```bash
# From the repo root
uvicorn dsh_hub.main:app --reload
```

API at `http://127.0.0.1:8000/docs`

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/sessions` | Create a new session |
| GET | `/sessions` | List all sessions |
| DELETE | `/sessions/{id}` | Delete a session by ID |

### State

Session data persists in `~/.dsh/storage/sessions.json`.

## Development

```bash
# Run tests
python -m pytest tests/ -v
```

See `CHANGELOG.md` for version history.

Maintainer: Alan Vo <alanvo@gmail.com>

---

Alan Vo · [alanvo.net](https://alanvo.net) · [X: @alanvoasi](https://x.com/alanvoasi)
