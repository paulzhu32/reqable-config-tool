"""Reqable 配置修改工具 - 二级代理配置模块

该模块负责读取、修改二级代理配置文件。
"""
import uuid
import os

from .config_io import read_json_config, write_json_config


def get_config_path():
    """获取二级代理配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(
        appdata, "Reqable", "config", "capture_secondary_proxy"
    )

def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return os.path.exists(get_config_path())


def read_config():
    """读取二级代理配置文件。

    Returns:
        dict: 配置内容。
    """
    return read_json_config(get_config_path(), {"isEnabled": False, "proxies": [], "index": 0})


def write_config(config):
    """写入二级代理配置文件。

    Args:
        config (dict): 配置内容。
    """
    write_json_config(get_config_path(), config)


def get_secondary_proxies():
    """获取所有二级代理规则列表。

    Returns:
        list: proxies 列表。
    """
    config = read_config()
    return config.get("proxies", [])


def add_secondary_proxy():
    """添加一条二级代理规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    config = read_config()
    new_rule = {
        "id": str(uuid.uuid4()),
        "name": "Reqable Config Tool",
        "host": "127.0.0.1",
        "port": 7890,
        "username": "",
        "password": "",
        "bypasses": [],
        "reverseBypass": True,
        "type": 0
    }
    config.setdefault("proxies", []).append(new_rule)
    config["index"] = len(config["proxies"])
    write_config(config)
    return new_rule


def delete_secondary_proxy(rule_id):
    """删除一条二级代理规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    config = read_config()
    proxies = config.get("proxies", [])
    for i, rule in enumerate(proxies):
        if rule.get("id") == rule_id:
            proxies.pop(i)
            config["index"] = len(proxies)
            write_config(config)
            return True
    return False
