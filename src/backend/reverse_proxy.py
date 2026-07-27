"""Reqable 配置修改工具 - 反向代理配置模块

该模块负责读取、修改反向代理配置文件。
"""
from .config_store import RuleConfigStore

STORE = RuleConfigStore(
    path_parts=("config", "capture_reverse_proxy"),
    list_key="proxies",
    empty_config={"isEnabled": False, "proxies": []},
)


def get_config_path():
    """获取反向代理配置文件路径。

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


def get_reverse_proxies():
    """获取所有反向代理规则列表。

    Returns:
        list: proxies 列表。
    """
    return STORE.get_rules()


def add_reverse_proxy():
    """添加一条反向代理规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    return STORE.add_rule({
        "name": "Reqable Config Tool",
        "localPort": 9101,
        "remoteHost": "127.0.0.1",
        "remotePort": 443,
        "security": True,
        "preserveHost": False,
        "isEnabled": False,
        "status": 0,
    })


def delete_reverse_proxy(rule_id):
    """删除一条反向代理规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    return STORE.delete_rule(rule_id)
