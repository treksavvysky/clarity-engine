# Clarity Engine

Clarity Engine turns a rough thought into something you can act on: a short diagnosis, one mission statement, one smallest next action, and a structured **Context Packet** behind them that you review before anything is saved.

It runs as a small local web app, an HTTP API, an MCP server for AI agents, and two command-line tools.

> **What it is today:** drafting is **rule-based**. No AI model is called. The mission and next action are built from sentence templates around your own words, and routing is a keyword check. The same input always gives the same output. It gives your thought a consistent shape; it does not interpret it.

## Why it exists

To reduce the distance between messy human intent and aligned action. It is **not** a task manager, backlog, or issue tracker, and it keeps no record of whether anything got done. Packets are one possible result of clarity, not the point of it.

## Example

You type:

| Question | Answer |
|---|---|
| What is on your mind? | `I want to plan the memory layer` |
| What makes this hard? | `Only 30 minutes` |

You get back:

- **Diagnosis:** `Strategic Route Grounded: SMI -> Clarity Engine -> Strategic Plan. Handed off to strategic deployment loop.`
- **Mission:** `Establish strategic framework and boundaries for: plan the memory layer`
- **Smallest next action:** `Draft a design note for 'plan the memory layer' specifically addressing how to handle the friction: 'Only 30 minutes'.`

"Handed off" is only wording: nothing is sent anywhere. If your text contains words such as `bug`, `fix`, or `deploy`, the diagnosis instead says it belongs in an issue tracker. It still drafts a mission.

## Quick start

Needs Python 3.12 (the version used by CI and the container).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/>. Answer the questions, press **Draft Mission**, read the result, then press **Approve & Save to Registry** if you want to keep it. Saved packets appear under **Registered Missions**.

With Docker instead (serves on port **8010**):

```bash
docker compose up -d --build
curl http://localhost:8010/healthz
```

> **No authentication.** Anyone who can reach the port can read and write packets. Keep it on a trusted network and do not expose it to the internet. The Compose file publishes port 8010 on all host interfaces.

## Ways to use it

| Interface | How | For |
|---|---|---|
| Web UI | `GET /` | People. **Advanced Mode** adds Diff and Editor tabs and shows raw JSON. |
| HTTP API | `POST /intents/draft`, `/packets/*` | Programs. Schema at `/openapi.json`. There is no Swagger page. |
| MCP server | `python -m app.mcp_server` (stdio) | AI agents. [`.mcp.json`](.mcp.json) expects a `.venv` in the repo root. |
| CLI | `python tools/lint_packet.py <file>` and `tools/compose_packet.py <file>` | Scripts and CI. |

## How it works

```
raw intent ──> draft (rules + templates) ──> you review ──> register ──> packets/registry/<sha>/
                       no files written                      manifest.json + packet.md
```

A packet's ID is the SHA-256 of its manifest, so identical content is stored once. Full details, including every endpoint and field, are in **[docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md)**.

## Tests

```bash
pytest -q
```

## Repository map

| Path | Contents |
|---|---|
| `app/` | FastAPI app (`main.py`), MCP server (`mcp_server.py`), packet store (`registry.py`) |
| `tools/` | Compose and lint logic, used by the CLI, API, and MCP server |
| `ui/index.html` | The whole web UI; no build step |
| `pcp_lite.schema.json` | The packet contract |
| `CONTEXT_PACKET_TEMPLATE.md` | The same structure as a fill-in Markdown form |
| `packets/examples/` | Example manifest used by tests and CI |
| `tests/` | Pytest suite |
| `docs/` | Documentation; see [docs/README.md](docs/README.md) |

Coding agents: read [AGENTS.md](AGENTS.md) first.

## Related systems

Clarity Engine is one part of a wider set: **SMI** (where meaning lives), **Anamnesis** (which past context still applies), **PCP** (what is currently true about a project), **Mnemos** (the human-facing workspace). Clarity Engine does not call any of them; it only names them in routes and documentation.

## License

See [LICENSE](LICENSE).
