"""Reqable 配置修改工具 - 断点配置模块

该模块负责读取、修改断点配置文件。
"""
from .config_store import RuleConfigStore

STORE = RuleConfigStore(
    path_parts=("user", "0", "config", "capture_breakpoint"),
    list_key="breakpoints",
    empty_config={"breakpoints": [], "isEnabled": False},
)


def get_config_path():
    """获取断点配置文件路径。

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


def get_breakpoints():
    """获取所有断点规则列表。

    Returns:
        list: breakpoints 列表。
    """
    return STORE.get_rules()


def add_breakpoint():
    """添加一条断点规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    return STORE.add_rule({
        "name": "Reqable Config Tool",
        "method": "",
        "url": "https://baidu.com",
        "wildcard": False,
        "isRequestEnabled": False,
        "isResponseEnabled": False,
        "isEnabled": False,
    })


def delete_breakpoint(rule_id):
    """删除一条断点规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    return STORE.delete_rule(rule_id)
