"""Unit tests for backend.breakpoint."""
import os

from backend import breakpoint as bp


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "user", "0", "config", "capture_breakpoint"
    )
    assert bp.get_config_path() == expected


def test_read_default_when_missing(appdata):
    assert bp.read_breakpoint_config() == {"breakpoints": [], "isEnabled": False}


def test_config_exists(appdata):
    assert bp.config_exists() is False
    bp.write_breakpoint_config({"breakpoints": []})
    assert bp.config_exists() is True


def test_add_breakpoint(appdata):
    rule = bp.add_breakpoint()
    assert rule["name"] == "Reqable Config Tool"
    assert rule["isRequestEnabled"] is False
    assert rule["isResponseEnabled"] is False
    assert bp.get_breakpoints() == [rule]


def test_add_breakpoint_unique_ids(appdata):
    first = bp.add_breakpoint()
    second = bp.add_breakpoint()
    assert first["id"] != second["id"]
    assert len(bp.get_breakpoints()) == 2


def test_delete_breakpoint(appdata):
    rule = bp.add_breakpoint()
    assert bp.delete_breakpoint(rule["id"]) is True
    assert bp.get_breakpoints() == []


def test_delete_breakpoint_missing(appdata):
    bp.add_breakpoint()
    assert bp.delete_breakpoint("missing") is False
    assert len(bp.get_breakpoints()) == 1
