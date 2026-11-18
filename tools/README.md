# Tools Directory

Deterministic CLI packet tools shared directly by the FastAPI app and MCP server:
- `compose_packet.py` — Normalizes a PCP-lite JSON manifest, computes its SHA-256 `context_sha`, and renders `packet.md`.
- `lint_packet.py` — Validates manifests against `pcp_lite.schema.json` and checks for vague language or untestable acceptance criteria.

## Usage
```bash
python tools/lint_packet.py packets/examples/context_packet_example.json
python tools/compose_packet.py packets/examples/context_packet_example.json
```
