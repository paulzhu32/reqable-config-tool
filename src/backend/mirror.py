"""Reqable 配置修改工具 - 镜像配置模块

该模块负责读取、修改镜像配置文件。
"""
from .config_store import RuleConfigStore

STORE = RuleConfigStore(
    path_parts=("user", "0", "config", "capture_mirror"),
    list_key="mirrors",
    empty_config={"mirrors": [], "isEnabled": False},
)


def get_config_path():
    """获取镜像配置文件路径。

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


def get_mirrors():
    """获取所有镜像规则列表。

    Returns:
        list: mirrors 列表。
    """
    return STORE.get_rules()


def add_mirror():
    """添加一条镜像规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    return STORE.add_rule({
        "pattern": "http://baidu.com",
        "replacement": "http://baidu.com",
        "headerStragety": 2,
        "sniStragety": 2,
        "certStragety": 2,
        "isEnabled": False,
    })


def delete_mirror(rule_id):
    """删除一条镜像规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    return STORE.delete_rule(rule_id)
