"""Filesystem-backed content-addressed packet registry.

Layout:
    <root>/<sha>/manifest.json    — normalized manifest (stable JSON)
    <root>/<sha>/packet.md        — rendered packet markdown

The registry is append-only at the API surface and idempotent: writing a sha
that already exists is a no-op.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent / "packets" / "registry"
SHA_PATTERN = re.compile(r"[0-9a-f]{64}")


def _root() -> Path:
    override = os.environ.get("CLARITY_REGISTRY_ROOT")
    return Path(override) if override else DEFAULT_ROOT


def _is_sha(sha: object) -> bool:
    return isinstance(sha, str) and SHA_PATTERN.fullmatch(sha) is not None


def _packet_dir(sha: str) -> Path:
    """Folder for a packet ID. Every filesystem access by ID goes through here."""
    if not _is_sha(sha):
        raise ValueError("Packet ID must be 64 lowercase hex characters.")
    return _root() / sha


def exists(sha: str) -> bool:
    return _is_sha(sha) and _packet_dir(sha).is_dir()


def write(sha: str, normalized_manifest_json: str, packet_md: str) -> bool:
    """Write a packet. Returns True if newly written, False if already present."""
    pdir = _packet_dir(sha)
    if pdir.is_dir():
        return False
    pdir.mkdir(parents=True, exist_ok=True)
    (pdir / "manifest.json").write_text(normalized_manifest_json, encoding="utf-8")
    (pdir / "packet.md").write_text(packet_md, encoding="utf-8")
    return True


def read(sha: str) -> dict | None:
    """Return {manifest, packet_md} or None if sha is unknown or not a valid ID."""
    if not _is_sha(sha):
        return None
    pdir = _packet_dir(sha)
    if not pdir.is_dir():
        return None
    manifest = json.loads((pdir / "manifest.json").read_text(encoding="utf-8"))
    packet_md = (pdir / "packet.md").read_text(encoding="utf-8")
    return {"manifest": manifest, "packet_md": packet_md}


def list_shas() -> list[str]:
    root = _root()
    if not root.is_dir():
        return []
    return sorted(p.name for p in root.iterdir() if p.is_dir() and _is_sha(p.name))
