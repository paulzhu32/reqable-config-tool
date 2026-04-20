"""Reqable 配置修改工具 - 多条件搜索配置模块

该模块负责管理 capture_filter 配置文件。
配置文件路径: %APPDATA%\\Reqable\\config\\capture_filter
"""
import os
import json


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
    """
    if not config_exists():
        return []
    
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        filters = data.get("searchFilters", [])
        result = []
        for i, item in enumerate(filters):
            name = item.get("name", "未命名")
            options = item.get("options", {})
            options_list = options.get("options", [])
            condition_count = len(options_list)
            result.append({
                "id": str(i),
                "name": name,
                "condition_count": condition_count
            })
        return result
    except Exception:
        return []


def add_capture_filter():
    """新增多条件搜索配置。

    新增的配置包含 10 个空搜索条件，logic 为 0。

    Returns:
        dict: 新增的配置项，包含 id, name, condition_count。
    """
    if not config_exists():
        return None
    
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # 新增配置模板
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
        
        if "searchFilters" not in data:
            data["searchFilters"] = []
        
        data["searchFilters"].append(new_filter)
        
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        new_id = str(len(data["searchFilters"]) - 1)
        return {
            "id": new_id,
            "name": new_filter["name"],
            "condition_count": 10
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
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        filters = data.get("searchFilters", [])
        idx = int(filter_id)
        
        if idx < 0 or idx >= len(filters):
            return False
        
        filters.pop(idx)
        data["searchFilters"] = filters
        
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return True
    except Exception:
        return False
