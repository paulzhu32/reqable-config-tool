"""Reqable 配置修改工具 - 网络限制配置模块

该模块负责读取、修改网络限制配置文件。
"""
import json
import uuid
import os


def get_config_path():
    """获取网络限制配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(
        appdata, "Reqable", "config", "capture_network_condition"
    )

def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return os.path.exists(get_config_path())


def read_config():
    """读取网络限制配置文件。

    Returns:
        dict: 配置内容。
    """
    config_path = get_config_path()
    if not os.path.exists(config_path):
        return {"isEnabled": False, "conditions": [], "index": 0}
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_config(config):
    """写入网络限制配置文件。

    Args:
        config (dict): 配置内容。
    """
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_network_conditions():
    """获取所有网络限制规则列表。

    Returns:
        list: conditions 列表。
    """
    config = read_config()
    return config.get("conditions", [])


def add_network_condition():
    """添加一条网络限制规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    config = read_config()
    new_rule = {
        "id": str(uuid.uuid4()),
        "name": "Reqable Config Tool",
        "endpoint": "http://baidu.com",
        "mode": 1
    }
    config.setdefault("conditions", []).append(new_rule)
    config["index"] = len(config["conditions"])
    write_config(config)
    return new_rule


def delete_network_condition(rule_id):
    """删除一条网络限制规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    config = read_config()
    conditions = config.get("conditions", [])
    for i, rule in enumerate(conditions):
        if rule.get("id") == rule_id:
            conditions.pop(i)
            config["index"] = len(conditions)
            write_config(config)
            return True
    return False
