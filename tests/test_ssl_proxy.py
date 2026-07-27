"""Unit tests for backend.ssl_proxy."""
import json
import os

from backend import ssl_proxy


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(str(appdata), "Reqable", "config", "capture_ssl_proxying")
    assert ssl_proxy.get_config_path() == expected


def test_config_exists_false_when_missing(appdata):
    assert ssl_proxy.config_exists() is False


def test_config_exists_true_when_present(appdata):
    ssl_proxy.write_ssl_proxy_config({"proxyings": [], "index": 0})
    assert ssl_proxy.config_exists() is True


def test_read_returns_default_when_missing(appdata):
    assert ssl_proxy.read_ssl_proxy_config() == {"proxyings": [], "index": 0}


def test_write_creates_dirs_and_round_trips(appdata):
    config = {"proxyings": [{"id": "1"}], "index": 1}
    ssl_proxy.write_ssl_proxy_config(config)

    assert os.path.exists(ssl_proxy.get_config_path())
    with open(ssl_proxy.get_config_path(), encoding="utf-8") as f:
        assert json.load(f) == config


def test_get_proxyings_empty_by_default(appdata):
    assert ssl_proxy.get_proxyings() == []


def test_add_proxying_defaults(appdata):
    rule = ssl_proxy.add_proxying("myrule", ["example.com"])

    assert rule["name"] == "myrule"
    assert rule["domains"] == ["example.com"]
    assert rule["mode"] == 0
    assert rule["silent"] is False
    assert rule["id"]
    assert ssl_proxy.get_proxyings() == [rule]


def test_add_proxying_custom_values_and_multiple(appdata):
    first = ssl_proxy.add_proxying("a", ["a.com"], mode=1, silent=True)
    second = ssl_proxy.add_proxying("b", ["b.com"])

    assert first["mode"] == 1 and first["silent"] is True
    assert first["id"] != second["id"]
    assert len(ssl_proxy.get_proxyings()) == 2


def test_delete_proxying_removes_and_updates_index(appdata):
    first = ssl_proxy.add_proxying("a", ["a.com"])
    ssl_proxy.add_proxying("b", ["b.com"])

    assert ssl_proxy.delete_proxying(first["id"]) is True
    remaining = ssl_proxy.get_proxyings()
    assert len(remaining) == 1
    assert remaining[0]["name"] == "b"
    assert ssl_proxy.read_ssl_proxy_config()["index"] == 1


def test_delete_proxying_missing_returns_false(appdata):
    ssl_proxy.add_proxying("a", ["a.com"])
    assert ssl_proxy.delete_proxying("does-not-exist") is False
    assert len(ssl_proxy.get_proxyings()) == 1
