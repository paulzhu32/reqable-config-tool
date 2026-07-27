"""Unit tests for backend.script."""
import os

from backend import script


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "user", "0", "config", "capture_script"
    )
    assert script.get_config_path() == expected


def test_read_default_when_missing(appdata):
    assert script.read_script_config() == {"scripts": [], "isEnabled": False}


def test_config_exists(appdata):
    assert script.config_exists() is False
    script.write_script_config({"scripts": []})
    assert script.config_exists() is True


def test_get_scripts_empty(appdata):
    assert script.get_scripts() == []


def test_add_script(appdata):
    rule = script.add_script()
    assert rule["name"] == "Reqable Config Tool"
    assert rule["id"]
    assert rule["revision"] == 0
    assert script.get_scripts() == [rule]


def test_add_script_unique_ids(appdata):
    first = script.add_script()
    second = script.add_script()
    assert first["id"] != second["id"]
    assert len(script.get_scripts()) == 2


def test_delete_script(appdata):
    rule = script.add_script()
    assert script.delete_script(rule["id"]) is True
    assert script.get_scripts() == []


def test_delete_script_missing(appdata):
    script.add_script()
    assert script.delete_script("missing") is False
    assert len(script.get_scripts()) == 1
