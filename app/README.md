# App Directory

Hosts the Clarity Engine runtime:
- `main.py` — FastAPI HTTP application (`v0.2.0`) exposing `/healthz`, `/intents/draft`, `/packets/*`, `/openapi.json`, `/docs`, and the static browser UI at `/` and `/ui/*`.
- `registry.py` — Content-addressed filesystem store under `packets/registry/<context_sha>/`.
- `mcp_server.py` — Host-only stdio MCP server (`python -m app.mcp_server`) exposing 9 Clarity Engine tools.

## Run locally
1. Install dependencies from the repository root:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server with auto-reload:
   ```bash
   uvicorn app.main:app --reload
   ```
3. Verify health:
   ```bash
   curl -s http://127.0.0.1:8000/healthz
   # {"status": "ok"}
   ```

Persistence is filesystem-only under `packets/registry/`; no database, auth, or outbound network calls are permitted.
