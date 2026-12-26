# How Clarity Engine works

The exact behaviour of the code, for agents and developers. If this disagrees with the code, the code is right: fix this file.

## Components

| File | Role |
|---|---|
| `tools/compose_packet.py` | Normalise a manifest, hash it, render Markdown |
| `tools/lint_packet.py` | Validate a manifest against `pcp_lite.schema.json`; add warnings |
| `app/registry.py` | Filesystem packet store |
| `app/main.py` | HTTP API, intent drafting logic, serves the UI |
| `app/mcp_server.py` | MCP tools over stdio |
| `ui/index.html` | Browser client of the HTTP API |

The MCP server reuses the tools and registry, and imports the drafting helpers from `app/main.py`. The response assembly for drafting and the diff logic are duplicated between the two, so change both together.

## The manifest

A packet starts as a JSON object. `pcp_lite.schema.json` is the contract; unknown fields are lint errors.

**Required:** `mission` (string); `current_reality`, `constraints`, `acceptance`, `required_artifacts`, `failure_modes`, `substage_gate` (non-empty string lists).

**Optional:** `project`, `stage`, `substage`, `version`, `notes`, `sources_of_truth`, `parent_sha` (64 hex characters), `callback_url` (stored, never called), and:

| Field | Allowed values |
|---|---|
| `risk_flags` | `high_blast_radius`, `needs_human_signoff`, `missing_info`, `network_required`, `destructive_action`, `secrets_involved`, `external_dependency` |
| `allowed_actions` | `git_read`, `git_write`, `filesystem_read`, `filesystem_write`, `http_read`, `http_write`, `docker`, `shell_exec`, `secrets_read`, `database_read`, `database_write` |
| `evidence_requirements` | `pr_link`, `commit_sha`, `test_output`, `diff`, `logs`, `screenshot`, `artifact_path`, `api_response` |

The linter's own checker does not enforce the `enum` values in this table. Treat them as the contract, and do not rely on lint to reject other values.

Example: [`packets/examples/context_packet_example.json`](../packets/examples/context_packet_example.json).

## Compose, hash, store

- **Normalised form:** `json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False)` plus a newline.
- **`context_sha`:** SHA-256 of the normalised UTF-8 text. Any change, including list order, gives a new ID.
- **`packet.md`:** fixed section order. `parent_sha` appears in the header; `callback_url` is not rendered.
- **Store:** `packets/registry/<sha>/{manifest.json,packet.md}`. Override the root with `CLARITY_REGISTRY_ROOT`. An ID that is not 64 lowercase hex characters is treated as unknown. Writing an existing ID does nothing. There is no update or delete.

## Lint

Errors (make `ok` false): not an object, missing required field, unknown field, wrong type, empty critical value, too few items, bad `parent_sha` or `callback_url` pattern.

Warnings (prefixed `[warning]`, do not affect `ok`): vague words (such as "should", "maybe", "etc") in `mission`, `acceptance`, `constraints`, `required_artifacts`; acceptance entries with no recognised action verb.

**Lint is advisory. `compose`, `register`, and `enqueue` do not run it**, so an invalid manifest can be stored. Lint first and stop if `ok` is false.

## Drafting from raw intent

`POST /intents/draft` (MCP: `draft_intent_tool`) writes nothing.

### Input

| Field | Required | Type | Effect |
|---|---|---|---|
| `raw_intent` | yes | string | Source of the mission |
| `human_constraints` (or `constraints`) | no | string (one per line) or list | Become manifest `constraints` |
| `additional_context` (or `context`) | no | string or list | Appended to `current_reality` |
| `route` | no | string or list | Replaces the suggested route |
| `known_project_context` | no | string | Appended to `current_reality` |
| `desired_output_mode` | no | `diagnosis`, `mission`, `packet`, `review` | Validated, then **ignored**: all four return the same output |

The MCP tool takes these as strings and does not accept the `constraints` or `context` aliases.

### Rules

1. **DevOps check.** Whole-word, case-insensitive match of: `bug`, `fix`, `refactor`, `deploy`, `ci/cd`, `cicd`, `pipeline`, `ticket`, `issue`, `hotfix`, `pull request`, `pr`, `github`, `gitlab`, `jenkins`, `docker-compose`, `kubernetes`, `k8s`, `patch`, `crash`, `error logs`, `test coverage`. A match adds a warning and the `external_dependency` flag. A mission is still produced.
2. **Route.** The one you pass, otherwise `DevOps Issue Tracker -> Continuous Improvement Cycle` on a match, otherwise `SMI -> Clarity Engine -> Strategic Plan`. The diagnosis also reads as DevOps if any route entry contains "DevOps". The web UI always sends a route, so the suggested route never applies there.
3. **Cleaning.** Leading phrases such as "I want to" or "we need to" are removed and a few vague words replaced.
4. **Mission.** `Establish strategic framework and boundaries for: <cleaned intent>`.
5. **Next action.** If `human_constraints` was supplied: a design-note sentence quoting the first constraint. Otherwise: a strategy-note sentence.
6. **Fixed fields.** `project`, `stage`, `substage`, `version`, `acceptance`, `failure_modes`, `substage_gate`, `allowed_actions` (`filesystem_read`), and `evidence_requirements` (`api_response`) are constants. `risk_flags` always includes `missing_info`.

### Output

`diagnosis`, `mission`, `smallest_next_action`, `packet_draft`, `ok`, `errors`, `warnings`. HTTP also returns `manifest` (same as `packet_draft`), `packet_md`, `context_sha`, and `registered: false`.

```bash
curl -s http://127.0.0.1:8000/intents/draft \
  -H 'Content-Type: application/json' \
  -d '{"raw_intent":"I want to plan the memory layer","human_constraints":"Only 30 minutes"}'
```

To keep a draft, send its `packet_draft` to `POST /packets/register`.

## HTTP API

| Method and path | Body | Returns |
|---|---|---|
| `GET /healthz` | | `{status: "ok"}` |
| `POST /intents/draft` | see above | draft |
| `POST /packets/lint` | manifest | `{ok, errors, warnings}` |
| `POST /packets/compose` | manifest | `{packet_md, manifest, context_sha}` |
| `POST /packets/register` | manifest | `{context_sha, registered}` (`false` if already stored) |
| `GET /packets` | | `{packets: [{context_sha, mission}]}` |
| `GET /packets/{sha}` | | `{context_sha, manifest, packet_md}` or 404 |
| `GET /packets/{sha}/ancestors` | | `{context_sha, ancestors}`, nearest parent first |
| `POST /packets/diff` | `{left, right}`, each an ID or a manifest | `{added, removed, changed}` by top-level field |
| `POST /packets/enqueue` | manifest | **Deprecated.** Registers and returns a task envelope with `task_id = context_sha` |
| `GET /openapi.json?server=<url>` | | OpenAPI schema; `server` is inserted for GPT Actions |
| `GET /`, `GET /ui/index.html` | | Web UI |

`/docs` (Swagger) is **not** served: the app sets `openapi_url=None` and provides its own schema route. Request bodies are untyped in the schema.

## MCP tools

Start with `python -m app.mcp_server`. [`.mcp.json`](../.mcp.json) runs `.venv/bin/python` from the repo root. The server is not part of the container, so it reads the registry of the checkout it runs in.

| Tool | Arguments |
|---|---|
| `draft_intent_tool` | `raw_intent`, optional strings as above |
| `lint_packet_tool`, `compose_packet_tool`, `register_packet_tool` | `manifest` |
| `get_packet_tool` | `context_sha` |
| `list_packets_tool` | none |
| `diff_packets_tool` | `left`, `right` |
| `check_action_tool` | `context_sha`, `action` returns `{allowed, reason}` |
| `enqueue_packet_tool` | `manifest` (legacy) |

`check_action_tool` only reports what a stored packet lists. It does not enforce anything.

## CLI

```bash
python tools/lint_packet.py manifest.json   # exit 1 on errors
python tools/compose_packet.py manifest.json
```

`compose_packet.py` writes `manifest.json`, `packet.md`, and `context_sha` **into the current directory**, overwriting files of those names. It reads stdin if no path is given.

## Deployment

`Dockerfile` (Python 3.12) runs Uvicorn on port 8000; `docker-compose.yml` publishes host port 8010 and mounts `./packets/registry`. `plannedintent` is the production host and `codejourney` the development workspace. Development settings (live reload, the `codejourney-proxy` network) belong in `docker-compose.override.yml`, which is not committed.

## Known gaps

- No authentication; not hardened for untrusted networks.
- Lint is not enforced on write, and does not check `enum` values.
- `desired_output_mode` has no effect.
- DevOps intents are flagged but not blocked, unlike the 2.0 design direction.
- No grounding against SMI, PCP, or Mnemos; routes are labels.
- Draft output is templated; there is no model-based interpretation.
- No Swagger page.
