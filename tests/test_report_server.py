"""Unit tests for backend.report_server."""
import os

from backend import report_server


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "config", "capture_report_server"
    )
    assert report_server.get_config_path() == expected


def test_read_default_when_missing(appdata):
    assert report_server.read_config() == {"isEnabled": False, "servers": []}


def test_config_exists(appdata):
    assert report_server.config_exists() is False
    report_server.write_config({"servers": []})
    assert report_server.config_exists() is True


def test_add_report_server(appdata):
    rule = report_server.add_report_server()
    assert rule["name"] == "Reqable Config Tool"
    assert rule["wildcard"] is True
    assert rule["encoding"] == 0
    assert report_server.get_report_servers() == [rule]


def test_add_report_server_unique_ids(appdata):
    first = report_server.add_report_server()
    second = report_server.add_report_server()
    assert first["id"] != second["id"]
    assert len(report_server.get_report_servers()) == 2


def test_delete_report_server(appdata):
    rule = report_server.add_report_server()
    assert report_server.delete_report_server(rule["id"]) is True
    assert report_server.get_report_servers() == []


def test_delete_report_server_missing(appdata):
    report_server.add_report_server()
    assert report_server.delete_report_server("missing") is False
    assert len(report_server.get_report_servers()) == 1
