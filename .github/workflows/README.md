# GitHub Workflows

Workflow definitions live here. `ci.yml` runs on every push and pull request. It installs Python 3.12, runs the tests, verifies `app.main:app` imports, lints the example manifest, and composes a packet from it.

Add or adjust workflows when new tooling or stages introduce additional checks; keep jobs network-free and deterministic.
