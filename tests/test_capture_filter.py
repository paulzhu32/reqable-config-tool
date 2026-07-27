"""Unit tests for backend.capture_filter.

``capture_filter`` resolves ``CONFIG_FILE`` at import time, so tests patch the
module-level constant to point at a temporary file instead of relying on
``APPDATA``.
"""
import json

import pytest

from backend import capture_filter


@pytest.fixture
def config_file(tmp_path, monkeypatch):
    path = tmp_path / "capture_filter"
    monkeypatch.setattr(capture_filter, "CONFIG_FILE", str(path))
    return path


def _write(config_file, data):
    with open(config_file, "w", encoding="utf-8") as f:
        json.dump(data, f)


def _read(config_file):
    with open(config_file, encoding="utf-8") as f:
        return json.load(f)


def test_config_exists(config_file):
    assert capture_filter.config_exists() is False
    _write(config_file, {"searchFilters": []})
    assert capture_filter.config_exists() is True


def test_get_capture_filters_missing_file(config_file):
    assert capture_filter.get_capture_filters() == []


def test_get_capture_filters_counts_conditions(config_file):
    _write(
        config_file,
        {
            "searchFilters": [
                {"name": "f1", "options": {"options": [{}, {}, {}]}},
                {"options": {"options": []}},
            ]
        },
    )
    result = capture_filter.get_capture_filters()
    assert result == [
        {"id": "0", "name": "f1", "condition_count": 3},
        {"id": "1", "name": "未命名", "condition_count": 0},
    ]


def test_get_capture_filters_invalid_json(config_file):
    config_file.write_text("not json", encoding="utf-8")
    assert capture_filter.get_capture_filters() == []


def test_add_capture_filter_missing_file(config_file):
    assert capture_filter.add_capture_filter() is None


def test_add_capture_filter_appends_ten_conditions(config_file):
    _write(config_file, {"searchFilters": []})
    result = capture_filter.add_capture_filter()

    assert result == {"id": "0", "name": "多条件搜索", "condition_count": 10}
    data = _read(config_file)
    assert len(data["searchFilters"]) == 1
    assert len(data["searchFilters"][0]["options"]["options"]) == 10


def test_add_capture_filter_creates_key_when_absent(config_file):
    _write(config_file, {})
    result = capture_filter.add_capture_filter()
    assert result["id"] == "0"
    assert "searchFilters" in _read(config_file)


def test_add_capture_filter_invalid_json_returns_none(config_file):
    config_file.write_text("{bad", encoding="utf-8")
    assert capture_filter.add_capture_filter() is None


def test_delete_capture_filter_missing_file(config_file):
    assert capture_filter.delete_capture_filter("0") is False


def test_delete_capture_filter_success(config_file):
    _write(config_file, {"searchFilters": [{"name": "a"}, {"name": "b"}]})
    assert capture_filter.delete_capture_filter("0") is True
    remaining = _read(config_file)["searchFilters"]
    assert len(remaining) == 1
    assert remaining[0]["name"] == "b"


def test_delete_capture_filter_out_of_range(config_file):
    _write(config_file, {"searchFilters": [{"name": "a"}]})
    assert capture_filter.delete_capture_filter("5") is False
    assert capture_filter.delete_capture_filter("-1") is False


def test_delete_capture_filter_non_numeric_id(config_file):
    _write(config_file, {"searchFilters": [{"name": "a"}]})
    assert capture_filter.delete_capture_filter("abc") is False
