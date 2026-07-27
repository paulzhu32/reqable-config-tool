"""Unit tests for backend.rewrite."""
import os

import pytest

from backend import rewrite


def test_get_config_path_uses_appdata(appdata):
    expected = os.path.join(
        str(appdata), "Reqable", "user", "0", "config", "capture_rewrite"
    )
    assert rewrite.get_config_path() == expected


def test_read_returns_default_when_missing(appdata):
    assert rewrite.read_rewrite_config() == {"rewrites": [], "isEnabled": False}


def test_write_round_trips(appdata):
    rewrite.write_rewrite_config({"rewrites": [], "isEnabled": True})
    assert rewrite.config_exists() is True
    assert rewrite.read_rewrite_config()["isEnabled"] is True


@pytest.mark.parametrize(
    "rewrite_type,expected",
    [
        (rewrite.REWRITE_TYPE_REDIRECT_URL, "重定向URL"),
        (rewrite.REWRITE_TYPE_REPLACE_REQUEST, "替换请求"),
        (rewrite.REWRITE_TYPE_REPLACE_RESPONSE, "替换响应"),
        (rewrite.REWRITE_TYPE_MODIFY_REQUEST, "修改请求"),
        (rewrite.REWRITE_TYPE_MODIFY_RESPONSE, "修改响应"),
        (999, "重定向URL"),
    ],
)
def test_get_rewrite_name(rewrite_type, expected):
    assert rewrite.get_rewrite_name(rewrite_type) == expected


@pytest.mark.parametrize(
    "raw,expected",
    [
        (0, 0),
        ("2", 2),
        (4, 4),
        (None, rewrite.REWRITE_TYPE_REDIRECT_URL),
        ("abc", rewrite.REWRITE_TYPE_REDIRECT_URL),
        (99, rewrite.REWRITE_TYPE_REDIRECT_URL),
        (-1, rewrite.REWRITE_TYPE_REDIRECT_URL),
    ],
)
def test_normalize_rewrite_type(raw, expected):
    assert rewrite.normalize_rewrite_type(raw) == expected


def test_build_replace_request_action():
    action = rewrite.build_replace_request_action()
    assert action["type"] == rewrite.REWRITE_TYPE_REPLACE_REQUEST
    assert action["method"] == "GET"
    assert action["headersEnabled"] is False


def test_build_replace_response_action():
    action = rewrite.build_replace_response_action()
    assert action["type"] == rewrite.REWRITE_TYPE_REPLACE_RESPONSE
    assert action["code"] == 200


def test_build_redirect_url_action():
    action = rewrite.build_redirect_url_action()
    assert action["type"] == rewrite.REWRITE_TYPE_REDIRECT_URL
    assert action["redirectUrl"] == "http://127.0.0.1"


@pytest.mark.parametrize(
    "action_type",
    [rewrite.REWRITE_TYPE_MODIFY_REQUEST, rewrite.REWRITE_TYPE_MODIFY_RESPONSE],
)
def test_build_modify_action(action_type):
    action = rewrite.build_modify_action(action_type)
    assert action["type"] == action_type
    assert action["modifies"] == []


@pytest.mark.parametrize(
    "rewrite_type",
    [
        rewrite.REWRITE_TYPE_REDIRECT_URL,
        rewrite.REWRITE_TYPE_REPLACE_REQUEST,
        rewrite.REWRITE_TYPE_REPLACE_RESPONSE,
        rewrite.REWRITE_TYPE_MODIFY_REQUEST,
        rewrite.REWRITE_TYPE_MODIFY_RESPONSE,
    ],
)
def test_build_rewrite_action_dispatch(rewrite_type):
    action = rewrite.build_rewrite_action(rewrite_type)
    assert action["type"] == rewrite_type


def test_build_rewrite_rule_shape():
    rule = rewrite.build_rewrite_rule(rewrite.REWRITE_TYPE_REDIRECT_URL)
    assert rule["id"]
    assert rule["name"] == "重定向URL"
    assert rule["isEnabled"] is False
    assert rule["action"]["type"] == rewrite.REWRITE_TYPE_REDIRECT_URL


def test_add_rewrite_default_type(appdata):
    rule = rewrite.add_rewrite()
    assert rule["action"]["type"] == rewrite.REWRITE_TYPE_REDIRECT_URL
    assert rewrite.get_rewrites() == [rule]


def test_add_rewrite_normalizes_invalid_type(appdata):
    rule = rewrite.add_rewrite("not-a-number")
    assert rule["action"]["type"] == rewrite.REWRITE_TYPE_REDIRECT_URL


def test_add_rewrite_string_type(appdata):
    rule = rewrite.add_rewrite("2")
    assert rule["action"]["type"] == rewrite.REWRITE_TYPE_REPLACE_RESPONSE


def test_delete_rewrite(appdata):
    first = rewrite.add_rewrite()
    rewrite.add_rewrite()
    assert rewrite.delete_rewrite(first["id"]) is True
    assert len(rewrite.get_rewrites()) == 1


def test_delete_rewrite_missing(appdata):
    assert rewrite.delete_rewrite("missing") is False
