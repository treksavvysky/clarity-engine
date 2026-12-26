"""Packet IDs must be 64 lowercase hex characters before they touch the filesystem."""

import pytest

from app import mcp_server, registry


@pytest.fixture
def outside(tmp_path, monkeypatch):
    """A readable packet-shaped folder that sits outside the registry root."""
    root = tmp_path / "registry"
    root.mkdir()
    monkeypatch.setenv("CLARITY_REGISTRY_ROOT", str(root))
    folder = tmp_path / "outside"
    folder.mkdir()
    (folder / "manifest.json").write_text('{"mission": "private", "allowed_actions": ["x"]}')
    (folder / "packet.md").write_text("private")
    return folder


def _bad_ids(outside):
    return ["../outside", str(outside), "..", "", "A" * 64, "0" * 63, "0" * 65, "0" * 64 + "\n"]


def test_registry_rejects_invalid_ids(outside):
    for bad in _bad_ids(outside):
        assert registry.read(bad) is None, repr(bad)
        assert registry.exists(bad) is False, repr(bad)
        with pytest.raises(ValueError):
            registry.write(bad, "{}", "")


def test_diff_endpoint_does_not_read_outside_registry(client, outside, example_manifest):
    for bad in _bad_ids(outside):
        response = client.post("/packets/diff", json={"left": bad, "right": example_manifest})
        assert response.status_code == 404, repr(bad)


def test_mcp_lookups_do_not_read_outside_registry(outside):
    for bad in _bad_ids(outside):
        with pytest.raises(ValueError):
            mcp_server.get_packet_tool(bad)
        with pytest.raises(ValueError):
            mcp_server.diff_packets_tool(bad, {})
        assert mcp_server.check_action_tool(bad, "x") == {"allowed": False, "reason": "unknown_packet"}
