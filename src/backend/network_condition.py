"""Reqable 配置修改工具 - 网络限制配置模块

该模块负责读取、修改网络限制配置文件。
"""
from .config_store import RuleConfigStore

STORE = RuleConfigStore(
    path_parts=("config", "capture_network_condition"),
    list_key="conditions",
    empty_config={"isEnabled": False, "conditions": [], "index": 0},
)


def get_config_path():
    """获取网络限制配置文件路径。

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


def get_network_conditions():
    """获取所有网络限制规则列表。

    Returns:
        list: conditions 列表。
    """
    return STORE.get_rules()


def add_network_condition():
    """添加一条网络限制规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    return STORE.add_rule({
        "name": "Reqable Config Tool",
        "endpoint": "http://baidu.com",
        "mode": 1,
    })


def delete_network_condition(rule_id):
    """删除一条网络限制规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    return STORE.delete_rule(rule_id)
