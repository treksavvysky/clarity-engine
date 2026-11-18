# Clarity Engine

Clarity Engine is **human-first intent clarification infrastructure**: it transforms raw, unstructured human intent into a clear strategic diagnosis, a single aligned mission, and one ephemeral smallest next action—with an optional, review-gated Context Packet manifest underneath.

## Why Clarity Engine Exists (Implicit Intent)

The **Clarity Engine** does not exist to create packets, and it is **not** a task manager, backlog queue, or DevOps issue tracker.

It exists to **reduce the distance between messy human intent and aligned strategic action.**

- **One-Intent / One-Mission:** One raw thought maps 1-to-1 to one strategic mission, preventing premature task decomposition and checklist bloat.
- **Route Diagnosis & Loop Separation:** Incoming intent is checked for continuous-improvement / DevOps work (`bug`, `fix`, `refactor`, `deploy`, `pipeline`, `ticket`, etc.) and flagged for external DevOps loops rather than masquerading as strategic design.
- **Ephemeral Smallest Next Move:** Friction from *"What makes this hard?"* is distilled into a single momentum seed—never a checklist—and Clarity Engine retains zero execution state.
- **Human-Readable Before Machine-Readable:** Plain-language `diagnosis`, `mission`, and `smallest_next_action` come first; the PCP-lite JSON manifest is background metadata.
- **Review-Gated Persistence:** Drafting is side-effect-free. Nothing is written to the filesystem registry until a human or caller explicitly approves and registers it.

Within the broader cognitive ecosystem:
- **SMI** tells the system where meaning lives.
- **Anamnesis** tells the system what past context still applies.
- **PCP** tells the system what is currently true about a project.
- **Mnemos** gives the human a human-facing cognitive workspace.
- **Clarity Engine** decides what the intent means *now* and preserves the bridge between thought and action.

See [docs/CLARITY-ENGINE-OVERVIEW.md](docs/CLARITY-ENGINE-OVERVIEW.md) and [docs/DESCRIPTION.md](docs/DESCRIPTION.md) for the full doctrine.

## Current State: Clarity Engine 2.0

Clarity Engine 2.0 (Phases 1–4) is implemented and verified (`59 passed` via `pytest -q`). See [docs/STATUS.md](docs/STATUS.md) and [docs/vision/current_reality.md](docs/vision/current_reality.md) for the full operational inventory.

| Surface | What Ships |
|---|---|
| **2.0 Intent Intake** | `POST /intents/draft` accepts the 5-question conversational fields (`raw_intent`, `human_constraints`, `additional_context`, `route`, `desired_output_mode`, plus `known_project_context` and backward-compatible `context`/`constraints`) and returns `{ diagnosis, mission, smallest_next_action, packet_draft, ... }` without registry writes. |
| **Browser UI (`/`)** | Build-free static UI (`ui/index.html`) defaulting to the 5-question **Intent Capture** wizard, 4-step plain-language output card, review-gated *"Approve & Save to Registry"*, and **Registered Missions** tab. **Advanced Mode** reveals **Diff**, **Editor**, optional overrides, and raw JSON. |
| **Packet & Registry API** | `POST /packets/compose`, `POST /packets/lint`, `POST /packets/register`, `GET /packets`, `GET /packets/{sha}`, `GET /packets/{sha}/ancestors`, `POST /packets/diff`, `/openapi.json?server=`, `/docs`, `/healthz`. |
| **Deprecated Enqueue** | `POST /packets/enqueue` is marked `deprecated=True` in FastAPI/OpenAPI to preserve loop separation from downstream task queues. |
| **MCP Server** | Stdio server (`python -m app.mcp_server`) exposing 9 tools: `draft_intent_tool`, `compose_packet_tool`, `lint_packet_tool`, `register_packet_tool`, `get_packet_tool`, `list_packets_tool`, `diff_packets_tool`, `check_action_tool`, and legacy `enqueue_packet_tool`. |
| **CLI Tools** | `tools/compose_packet.py` and `tools/lint_packet.py` for deterministic local composition, SHA-256 hashing, and schema/ambiguity linting. |
| **Docker** | `Dockerfile` + `docker-compose.yml` running the FastAPI service on host port `8010` with `./packets/registry` mounted (host-specific dev overrides via gitignored `docker-compose.override.yml`). |

## Repository Structure
```
clarity-engine/
├── AGENTS.md                       # Operating guide for coding agents
├── CLAUDE.md                       # Claude Code guidance
├── GEMINI.md                       # Gemini CLI guidance
├── CONTEXT_PACKET_TEMPLATE.md      # Paste-ready Context Packet skeleton
├── pcp_lite.schema.json            # PCP-lite JSON Schema contract
├── Dockerfile / docker-compose.yml # Containerized FastAPI service (port 8010)
├── requirements.txt                # fastapi, uvicorn, pytest, mcp
├── app/
│   ├── main.py                     # FastAPI app v0.2.0 (HTTP API + UI mount)
│   ├── mcp_server.py               # Host-only stdio MCP server (9 tools)
│   └── registry.py                 # Content-addressed filesystem store
├── tools/                          # compose_packet.py, lint_packet.py
├── packets/
│   ├── examples/                   # Golden example manifest
│   └── registry/                   # Runtime packet store (gitignored)
├── ui/                             # Static browser UI (index.html)
├── tests/                          # Pytest suite (59 tests)
├── docs/                           # Status, guides, overview, and vision/roadmap
└── .github/workflows/ci.yml
```

## How to Run

### Local HTTP Service + UI
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# UI:       http://127.0.0.1:8000/
# API docs: http://127.0.0.1:8000/docs
# Health:   curl http://127.0.0.1:8000/healthz
```

### Docker
```bash
docker compose up -d --build
curl http://localhost:8010/healthz
```

### Run Tests
```bash
pytest -q
```

### Draft Intent over HTTP (2.0 Conversational Intake)
```bash
curl -s -X POST http://127.0.0.1:8000/intents/draft \
  -H "Content-Type: application/json" \
  -d '{
    "raw_intent": "Clarify how Mnemos relates to SMI without building a new database.",
    "human_constraints": "Too many overlapping terms between memory and workspace.",
    "additional_context": "Mnemos is the human-facing cognitive workspace.",
    "route": "Strategic Plan",
    "desired_output_mode": "mission"
  }'
```

The response prioritizes the 4-step plain-language output (`diagnosis`, `mission`, `smallest_next_action`, `packet_draft`) alongside backward-compatible lint and composition fields (`ok`, `errors`, `warnings`, `manifest`, `packet_md`, `context_sha`, `registered: false`). Send the reviewed manifest to `POST /packets/register` only when you want to persist it.

### Compose, Lint, & Registry over HTTP
```bash
curl -s -X POST http://127.0.0.1:8000/packets/compose \
  -H "Content-Type: application/json" \
  -d @packets/examples/context_packet_example.json

curl -s -X POST http://127.0.0.1:8000/packets/lint \
  -H "Content-Type: application/json" \
  -d @packets/examples/context_packet_example.json

curl -s -X POST http://127.0.0.1:8000/packets/register \
  -H "Content-Type: application/json" \
  -d @packets/examples/context_packet_example.json

curl -s http://127.0.0.1:8000/packets
curl -s http://127.0.0.1:8000/packets/<sha>
curl -s http://127.0.0.1:8000/packets/<sha>/ancestors
```

### MCP Server (Host-Only Stdio)
The repo ships `.mcp.json` pointing to `.venv/bin/python -m app.mcp_server`:
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m app.mcp_server
```
Exposes 9 tools: `draft_intent_tool`, `compose_packet_tool`, `lint_packet_tool`, `register_packet_tool`, `get_packet_tool`, `list_packets_tool`, `diff_packets_tool`, `check_action_tool`, and legacy `enqueue_packet_tool`.

### CLI Tools
```bash
python tools/lint_packet.py packets/examples/context_packet_example.json
python tools/compose_packet.py packets/examples/context_packet_example.json
```

## Constraints
- **Deterministic outputs:** Same input produces identical `packet_md`, normalized `manifest`, and `context_sha`.
- **No outbound network calls:** `callback_url` is transport-only metadata.
- **Filesystem-only persistence:** Stored under `packets/registry/<sha>/`. No database, no auth.
- **Offline CI:** Tests and packet checks require no network or secrets.

## Continuous Integration
CI runs on every push and pull request via [`.github/workflows/ci.yml`](.github/workflows/ci.yml): verifies `app.main:app` imports, runs `pytest -q`, and lints/composes `packets/examples/context_packet_example.json`.

## Further Context
- [docs/STATUS.md](docs/STATUS.md) — current operational status of Clarity Engine 2.0
- [docs/INTENT_CAPTURE_GUIDE.md](docs/INTENT_CAPTURE_GUIDE.md) — human-side guide for capturing honest raw intent
- [docs/vision/CLARITY-ENGINE-2.0-DESIGN-DIRECTION.md](docs/vision/CLARITY-ENGINE-2.0-DESIGN-DIRECTION.md) — 2.0 architecture direction
- [docs/vision/CLARITY-ENGINE-2.0-ROADMAP.md](docs/vision/CLARITY-ENGINE-2.0-ROADMAP.md) — completed 2.0 implementation roadmap
- [docs/vision/current_reality.md](docs/vision/current_reality.md) — facts-only inventory of the active system

## License
Apache License 2.0 (see `LICENSE`).

## Contact
Maintained by **@treksavvy**.
