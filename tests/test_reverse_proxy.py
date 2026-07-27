"""Unit tests for backend.reverse_proxy."""
import os

from backend import reverse_proxy


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "config", "capture_reverse_proxy"
    )
    assert reverse_proxy.get_config_path() == expected


def test_read_default_when_missing(appdata):
    assert reverse_proxy.read_config() == {"isEnabled": False, "proxies": []}


def test_config_exists(appdata):
    assert reverse_proxy.config_exists() is False
    reverse_proxy.write_config({"proxies": []})
    assert reverse_proxy.config_exists() is True


def test_add_reverse_proxy(appdata):
    rule = reverse_proxy.add_reverse_proxy()
    assert rule["name"] == "Reqable Config Tool"
    assert rule["localPort"] == 9101
    assert rule["remotePort"] == 443
    assert reverse_proxy.get_reverse_proxies() == [rule]


def test_add_reverse_proxy_unique_ids(appdata):
    first = reverse_proxy.add_reverse_proxy()
    second = reverse_proxy.add_reverse_proxy()
    assert first["id"] != second["id"]
    assert len(reverse_proxy.get_reverse_proxies()) == 2


def test_delete_reverse_proxy(appdata):
    rule = reverse_proxy.add_reverse_proxy()
    assert reverse_proxy.delete_reverse_proxy(rule["id"]) is True
    assert reverse_proxy.get_reverse_proxies() == []


def test_delete_reverse_proxy_missing(appdata):
    reverse_proxy.add_reverse_proxy()
    assert reverse_proxy.delete_reverse_proxy("missing") is False
    assert len(reverse_proxy.get_reverse_proxies()) == 1
