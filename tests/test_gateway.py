"""Unit tests for backend.gateway."""
import os

from backend import gateway


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "user", "0", "config", "capture_gateway"
    )
    assert gateway.get_config_path() == expected


def test_read_default_when_missing(appdata):
    assert gateway.read_gateway_config() == {"gateways": [], "isEnabled": False}


def test_config_exists(appdata):
    assert gateway.config_exists() is False
    gateway.write_gateway_config({"gateways": []})
    assert gateway.config_exists() is True


def test_add_gateway(appdata):
    rule = gateway.add_gateway()
    assert rule["name"] == "Reqable Config Tool"
    assert rule["action"] == 0
    assert rule["wildcard"] is True
    assert gateway.get_gateways() == [rule]


def test_add_gateway_unique_ids(appdata):
    first = gateway.add_gateway()
    second = gateway.add_gateway()
    assert first["id"] != second["id"]
    assert len(gateway.get_gateways()) == 2


def test_delete_gateway(appdata):
    rule = gateway.add_gateway()
    assert gateway.delete_gateway(rule["id"]) is True
    assert gateway.get_gateways() == []


def test_delete_gateway_missing(appdata):
    gateway.add_gateway()
    assert gateway.delete_gateway("missing") is False
    assert len(gateway.get_gateways()) == 1
