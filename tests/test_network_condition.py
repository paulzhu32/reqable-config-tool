"""Unit tests for backend.network_condition."""
import os

from backend import network_condition


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "config", "capture_network_condition"
    )
    assert network_condition.get_config_path() == expected


def test_read_default_when_missing(appdata):
    assert network_condition.read_config() == {
        "isEnabled": False,
        "conditions": [],
        "index": 0,
    }


def test_config_exists(appdata):
    assert network_condition.config_exists() is False
    network_condition.write_config({"conditions": []})
    assert network_condition.config_exists() is True


def test_add_network_condition_updates_index(appdata):
    rule = network_condition.add_network_condition()
    assert rule["name"] == "Reqable Config Tool"
    assert rule["mode"] == 1
    assert network_condition.get_network_conditions() == [rule]
    assert network_condition.read_config()["index"] == 1


def test_add_network_condition_unique_ids(appdata):
    first = network_condition.add_network_condition()
    second = network_condition.add_network_condition()
    assert first["id"] != second["id"]
    assert network_condition.read_config()["index"] == 2


def test_delete_network_condition_updates_index(appdata):
    first = network_condition.add_network_condition()
    network_condition.add_network_condition()
    assert network_condition.delete_network_condition(first["id"]) is True
    assert len(network_condition.get_network_conditions()) == 1
    assert network_condition.read_config()["index"] == 1


def test_delete_network_condition_missing(appdata):
    network_condition.add_network_condition()
    assert network_condition.delete_network_condition("missing") is False
    assert len(network_condition.get_network_conditions()) == 1
