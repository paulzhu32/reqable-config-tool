"""Reqable 配置修改工具 - 多条件搜索配置模块

该模块负责管理 capture_filter 配置文件。
配置文件路径: %APPDATA%\\Reqable\\config\\capture_filter
"""
import os

from .config_store import get_reqable_path, read_json, write_json

CONFIG_FILE = get_reqable_path("config", "capture_filter")

CONDITION_COUNT = 10


def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return os.path.exists(CONFIG_FILE)


def get_capture_filters():
    """获取所有多条件搜索配置。

    Returns:
        list: 配置列表，每项包含 id, name, condition_count。
    """
    if not config_exists():
        return []

    try:
        data = read_json(CONFIG_FILE, {})
        filters = data.get("searchFilters", [])
        return [
            {
                "id": str(index),
                "name": item.get("name", "未命名"),
                "condition_count": len(item.get("options", {}).get("options", [])),
            }
            for index, item in enumerate(filters)
        ]
    except Exception:
        return []


def build_capture_filter():
    """构造一条默认的多条件搜索配置。

    Returns:
        dict: 包含 CONDITION_COUNT 个空搜索条件的配置。
    """
    return {
        "name": "多条件搜索",
        "options": {
            "options": [
                {
                    "type": "all",
                    "payload": {
                        "keyword": "",
                        "caseSensitive": False,
                        "deepSearch": False,
                        "matchType": "contains"
                    },
                    "isEnabled": False
                } for _ in range(CONDITION_COUNT)
            ],
            "logic": 0
        }
    }


def add_capture_filter():
    """新增多条件搜索配置。

    新增的配置包含 10 个空搜索条件，logic 为 0。

    Returns:
        dict: 新增的配置项，包含 id, name, condition_count。
    """
    if not config_exists():
        return None

    try:
        data = read_json(CONFIG_FILE, {})
        new_filter = build_capture_filter()
        filters = data.setdefault("searchFilters", [])
        filters.append(new_filter)
        write_json(CONFIG_FILE, data)

        return {
            "id": str(len(filters) - 1),
            "name": new_filter["name"],
            "condition_count": CONDITION_COUNT
        }
    except Exception:
        return None


def delete_capture_filter(filter_id):
    """删除指定的多条件搜索配置。

    Args:
        filter_id (str): 配置 ID。

    Returns:
        bool: 成功返回 True，否则返回 False。
    """
    if not config_exists():
        return False

    try:
        data = read_json(CONFIG_FILE, {})
        filters = data.get("searchFilters", [])
        index = int(filter_id)

        if index < 0 or index >= len(filters):
            return False

        filters.pop(index)
        data["searchFilters"] = filters
        write_json(CONFIG_FILE, data)
        return True
    except Exception:
        return False
