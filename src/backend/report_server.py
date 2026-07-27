"""Reqable 配置修改工具 - 报告服务器配置模块

该模块负责读取、修改报告服务器配置文件。
"""
from .config_store import RuleConfigStore

STORE = RuleConfigStore(
    path_parts=("config", "capture_report_server"),
    list_key="servers",
    empty_config={"isEnabled": False, "servers": []},
)


def get_config_path():
    """获取报告服务器配置文件路径。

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


def get_report_servers():
    """获取所有报告服务器规则列表。

    Returns:
        list: servers 列表。
    """
    return STORE.get_rules()


def add_report_server():
    """添加一条报告服务器规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    return STORE.add_rule({
        "name": "Reqable Config Tool",
        "pattern": "http://baidu.com",
        "wildcard": True,
        "url": "http://baidu.com",
        "tag": "",
        "encoding": 0,
        "isEnabled": False,
    })


def delete_report_server(rule_id):
    """删除一条报告服务器规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    return STORE.delete_rule(rule_id)
