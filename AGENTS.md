# AGENTS.md — Guide for coding agents

The single operating guide for any agent working in this repository. `CLAUDE.md` and `GEMINI.md` point here.

## Read first

1. [README.md](README.md): what the project is.
2. [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md): exact behaviour, endpoints, fields, and known gaps.
3. [docs/vision/current_reality.md](docs/vision/current_reality.md): facts-only inventory.

## Mission

Clarity Engine exists to **reduce the cognitive load between raw human intent and aligned strategic action**. Packets are one downstream artifact of clarity, not its definition. Keep changes small, testable, and reversible.

Direction: [mission](docs/vision/mission.md) and [2.0 design direction](docs/vision/CLARITY-ENGINE-2.0-DESIGN-DIRECTION.md). The design direction describes intentions that are only partly built.

## Commands

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest -q
pytest tests/test_app_health.py -v                                   # one file
python tools/lint_packet.py packets/examples/context_packet_example.json
python tools/compose_packet.py packets/examples/context_packet_example.json   # writes into the current directory
docker compose up -d --build                                         # port 8010
```

Set `CLARITY_REGISTRY_ROOT` to a temporary directory when experimenting, so you do not add packets to the real store.

## Product rules

1. **Five-question intake:** what is on your mind; what makes this hard; what context matters; where should it route; what do you want back.
2. **Human-readable first:** diagnosis, mission, next action. The JSON manifest stays in the background.
3. **One intent, one mission.** Merge intents only if they share object, failure condition, desired state, execution path, and review criteria.
4. **Smallest next move:** one action, no checklist, no memory of whether it was done.
5. **No silent context generation:** mark gaps (`missing_info`); do not invent facts.

## Out of scope

Task tracking, backlogs, PDCA/QRCI/Hoshin loops ([handled elsewhere](docs/vision/DEVOPS-CONTINUOUS-IMPROVEMENT-LOOP.md)), databases, authentication, background workers, outbound network calls, secrets handling, and a UI build toolchain. Add any of these only on explicit request.

## Change rules

- **Contract:** a change to packet structure updates `pcp_lite.schema.json`, `CONTEXT_PACKET_TEMPLATE.md`, `tools/`, tests, and docs together. Prefer optional fields; new required fields need a migration plan.
- **Determinism:** the same input must produce the same output.
- **Parity:** draft response assembly and diff logic exist in both `app/main.py` and `app/mcp_server.py`. Change both.
- **Docs:** when behaviour, setup, or endpoints change, update `README.md`, `docs/HOW_IT_WORKS.md`, `docs/STATUS.md`, and `docs/vision/current_reality.md`.
- **Dependencies:** FastAPI, Uvicorn, pytest, and `mcp` are approved. New ones need a note in a stage mission.
- **Tests:** offline, no secrets, green at every commit on `main`. Do not remove working behaviour without a replacement.
- **Registry data:** never commit `packets/registry/`.
- **Containers:** update `Dockerfile` / `docker-compose.yml` if the entrypoint, port, or dependencies change. The MCP server stays on the host. Add a public vhost only on explicit request.

## Workflow

1. Confirm which stage or task the change belongs to and what it affects.
2. Update the schema and template first if the contract changes, then tools, then docs.
3. Run tests and lint the example manifest.
4. Commit each completed task without waiting to be asked: one task per commit, with a subject saying what changed (add the `Stage-XX.Y` label if it has one) and a body saying why.
5. For 2.0 work, mark the item in the [roadmap](docs/vision/CLARITY-ENGINE-2.0-ROADMAP.md) with `[x]`, the commit hash, and one line of evidence.
