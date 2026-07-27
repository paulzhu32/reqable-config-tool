"""Reqable 配置修改工具 - 多条件搜索配置模块

该模块负责管理 capture_filter 配置文件。
配置文件路径: %APPDATA%\\Reqable\\config\\capture_filter
"""
import os

from .config_io import read_json_config, write_json_config
from .errors import ConfigError


CONFIG_DIR = os.path.join(os.environ.get("APPDATA", ""), "Reqable", "config")
CONFIG_FILE = os.path.join(CONFIG_DIR, "capture_filter")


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

    Raises:
        ConfigError: 配置文件读取或解析失败。
    """
    data = read_json_config(CONFIG_FILE, {"searchFilters": []})

    filters = data.get("searchFilters", [])
    result = []
    for i, item in enumerate(filters):
        name = item.get("name", "未命名")
        options = item.get("options", {})
        options_list = options.get("options", [])
        result.append({
            "id": str(i),
            "name": name,
            "condition_count": len(options_list)
        })
    return result


def add_capture_filter():
    """新增多条件搜索配置。

    新增的配置包含 10 个空搜索条件，logic 为 0。

    Returns:
        dict: 新增的配置项，包含 id, name, condition_count。

    Raises:
        ConfigError: 配置文件不存在，或读写失败。
    """
    if not config_exists():
        raise ConfigError(
            f"配置文件不存在: {CONFIG_FILE}，请先在 Reqable 中手动添加一次该配置"
        )

    data = read_json_config(CONFIG_FILE, {"searchFilters": []})

    new_filter = {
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
                } for _ in range(10)
            ],
            "logic": 0
        }
    }

    data.setdefault("searchFilters", []).append(new_filter)
    write_json_config(CONFIG_FILE, data)

    return {
        "id": str(len(data["searchFilters"]) - 1),
        "name": new_filter["name"],
        "condition_count": 10
    }


def delete_capture_filter(filter_id):
    """删除指定的多条件搜索配置。

    Args:
        filter_id (str): 配置 ID。

    Returns:
        bool: 成功返回 True，指定配置不存在返回 False。

    Raises:
        ConfigError: 配置 ID 非法，或配置文件读写失败。
    """
    if not config_exists():
        return False

    data = read_json_config(CONFIG_FILE, {"searchFilters": []})

    filters = data.get("searchFilters", [])
    try:
        idx = int(filter_id)
    except (TypeError, ValueError) as error:
        raise ConfigError(f"非法的配置 ID: {filter_id}") from error

    if idx < 0 or idx >= len(filters):
        return False

    filters.pop(idx)
    data["searchFilters"] = filters
    write_json_config(CONFIG_FILE, data)

    return True
