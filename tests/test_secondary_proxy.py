"""Unit tests for backend.secondary_proxy."""
import os

from backend import secondary_proxy


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "config", "capture_secondary_proxy"
    )
    assert secondary_proxy.get_config_path() == expected


def test_read_default_when_missing(appdata):
    assert secondary_proxy.read_config() == {
        "isEnabled": False,
        "proxies": [],
        "index": 0,
    }


def test_config_exists(appdata):
    assert secondary_proxy.config_exists() is False
    secondary_proxy.write_config({"proxies": []})
    assert secondary_proxy.config_exists() is True


def test_add_secondary_proxy_updates_index(appdata):
    rule = secondary_proxy.add_secondary_proxy()
    assert rule["host"] == "127.0.0.1"
    assert rule["port"] == 7890
    assert secondary_proxy.get_secondary_proxies() == [rule]
    assert secondary_proxy.read_config()["index"] == 1


def test_add_secondary_proxy_unique_ids(appdata):
    first = secondary_proxy.add_secondary_proxy()
    second = secondary_proxy.add_secondary_proxy()
    assert first["id"] != second["id"]
    assert secondary_proxy.read_config()["index"] == 2


def test_delete_secondary_proxy_updates_index(appdata):
    first = secondary_proxy.add_secondary_proxy()
    secondary_proxy.add_secondary_proxy()
    assert secondary_proxy.delete_secondary_proxy(first["id"]) is True
    assert len(secondary_proxy.get_secondary_proxies()) == 1
    assert secondary_proxy.read_config()["index"] == 1


def test_delete_secondary_proxy_missing(appdata):
    secondary_proxy.add_secondary_proxy()
    assert secondary_proxy.delete_secondary_proxy("missing") is False
    assert len(secondary_proxy.get_secondary_proxies()) == 1
