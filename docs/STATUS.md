# Clarity Engine — Current Status

**Active Version:** Clarity Engine 2.0 (FastAPI app `0.2.0`)  
**Roadmap State:** Clarity Engine 2.0 Phases 1–4 complete; Docker Compose decoupled for production (`plannedintent`) and local dev (`codejourney`).  
**Test Suite:** 59 passed (`pytest -q`).

---

## 1. Strategic Purpose & Current Behavior
Clarity Engine is a **human-first intent clarifier and strategic mission compiler**. Rather than acting as a task manager or DevOps ticket queue, it reduces the cognitive load between messy human intent and aligned strategic action:
- **5-Question Conversational Intake:** Captures raw intent, friction/constraints, relevant context, routing target, and desired output density.
- **Route Diagnosis & Loop Separation:** Uses word-boundary keyword matching to detect continuous-improvement / DevOps tasks (`bug`, `fix`, `refactor`, `deploy`, `pipeline`, etc.) and flags them for external DevOps loops instead of treating them as strategic missions.
- **4-Step Plain-Language Output:** Returns `diagnosis`, `mission` (1-to-1 with raw intent), `smallest_next_action` (a single ephemeral momentum seed derived from friction, with no checklists), and `packet_draft` (background PCP-lite manifest).
- **Review-Gated Persistence:** Drafting (`POST /intents/draft` and `draft_intent_tool`) is side-effect-free. Packets are persisted to `packets/registry/<sha>/` only upon explicit registration.

---

## 2. Component Status

| Component | Location | Status | Notes |
|---|---|---|---|
| **HTTP API** | `app/main.py` | Active (`v0.2.0`) | Serves `/healthz`, `/intents/draft`, `/packets/compose`, `/packets/lint`, `/packets/register`, `/packets`, `/packets/{sha}`, `/packets/{sha}/ancestors`, `/packets/diff`, `/openapi.json`, `/`, and `/ui/*`. |
| **Legacy Enqueue** | `app/main.py` | Deprecated | `POST /packets/enqueue` is marked `deprecated=True` in FastAPI/OpenAPI to enforce loop separation from downstream task queues. |
| **Browser UI** | `ui/index.html` | Active (2.0) | Build-free static UI. Defaults to the 5-question **Intent Capture** wizard, 4-step output card, and **Registered Missions** tab. **Advanced Mode** reveals **Diff**, **Editor**, optional project context/route overrides, and raw JSON manifests. |
| **MCP Server** | `app/mcp_server.py` | Active (9 tools) | Stdio server exposing `draft_intent_tool`, `compose_packet_tool`, `lint_packet_tool`, `register_packet_tool`, `get_packet_tool`, `list_packets_tool`, `diff_packets_tool`, `check_action_tool`, and legacy `enqueue_packet_tool`. |
| **CLI Tools** | `tools/` | Active | `compose_packet.py` and `lint_packet.py` provide deterministic packet compilation, SHA-256 hashing, and schema/ambiguity linting. |
| **Registry** | `app/registry.py` | Active | Content-addressed filesystem store under `packets/registry/<sha>/` (gitignored). |
| **Containerization** | `Dockerfile`, `docker-compose.yml` | Active | Runs `uvicorn app.main:app --host 0.0.0.0 --port 8000`, exposes host port `8010`, and mounts `./packets/registry:/app/packets/registry`. Host-specific dev overrides live in gitignored `docker-compose.override.yml`. |

---

## 3. Verification Snapshot
- **Unit & Integration Tests:** `pytest -q` → `59 passed` covering CLI tools, schema/ambiguity linting, HTTP endpoints, 2.0 conversational intake & 4-step output, DevOps diagnosis, registry/lineage/diffing, MCP parity, and static UI serving.
- **CI Pipeline (`.github/workflows/ci.yml`):** Verifies `app.main:app` import, runs `pytest -q`, lints `packets/examples/context_packet_example.json`, and composes the example manifest.

---

## 4. Known Gaps
See [HOW_IT_WORKS.md](HOW_IT_WORKS.md#known-gaps). Most important: no authentication, lint is not enforced on write, `desired_output_mode` is ignored, and drafting is rule-based.

---

## 5. Intentional Boundaries (Out of Scope)
- No database or authentication (filesystem registry only).
- No task tracking, checklists, execution state, or continuous-improvement loops (PDCA/QRCI).
- No outbound network callbacks (`callback_url` is transport-only metadata).
- MCP server (`app/mcp_server.py`) runs on the host via stdio (`.mcp.json`), not inside the Docker container.
