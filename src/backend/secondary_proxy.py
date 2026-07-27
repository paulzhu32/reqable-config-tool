"""Reqable 配置修改工具 - 二级代理配置模块

该模块负责读取、修改二级代理配置文件。
"""
from .config_store import RuleConfigStore

STORE = RuleConfigStore(
    path_parts=("config", "capture_secondary_proxy"),
    list_key="proxies",
    empty_config={"isEnabled": False, "proxies": [], "index": 0},
)


def get_config_path():
    """获取二级代理配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    return STORE.get_config_path()


def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return STORE.config_exists()


def get_secondary_proxies():
    """获取所有二级代理规则列表。

    Returns:
        list: proxies 列表。
    """
    return STORE.get_rules()


def add_secondary_proxy():
    """添加一条二级代理规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    return STORE.add_rule({
        "name": "Reqable Config Tool",
        "host": "127.0.0.1",
        "port": 7890,
        "username": "",
        "password": "",
        "bypasses": [],
        "reverseBypass": True,
        "type": 0,
    })


def delete_secondary_proxy(rule_id):
    """删除一条二级代理规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    return STORE.delete_rule(rule_id)
