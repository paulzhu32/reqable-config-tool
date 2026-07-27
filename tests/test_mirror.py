"""Unit tests for backend.mirror."""
import os

from backend import mirror


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "user", "0", "config", "capture_mirror"
    )
    assert mirror.get_config_path() == expected


def test_read_default_when_missing(appdata):
    assert mirror.read_mirror_config() == {"mirrors": [], "isEnabled": False}


def test_config_exists(appdata):
    assert mirror.config_exists() is False
    mirror.write_mirror_config({"mirrors": []})
    assert mirror.config_exists() is True


def test_add_mirror(appdata):
    rule = mirror.add_mirror()
    assert rule["pattern"] == "http://baidu.com"
    assert rule["headerStragety"] == 2
    assert rule["isEnabled"] is False
    assert mirror.get_mirrors() == [rule]


def test_add_mirror_unique_ids(appdata):
    first = mirror.add_mirror()
    second = mirror.add_mirror()
    assert first["id"] != second["id"]
    assert len(mirror.get_mirrors()) == 2


def test_delete_mirror(appdata):
    rule = mirror.add_mirror()
    assert mirror.delete_mirror(rule["id"]) is True
    assert mirror.get_mirrors() == []


def test_delete_mirror_missing(appdata):
    mirror.add_mirror()
    assert mirror.delete_mirror("missing") is False
    assert len(mirror.get_mirrors()) == 1
