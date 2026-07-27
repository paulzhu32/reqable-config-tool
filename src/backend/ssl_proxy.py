"""Reqable 配置修改工具 - SSL 代理配置模块

该模块负责读取、修改 SSL 代理配置文件。
"""
from .config_store import RuleConfigStore

STORE = RuleConfigStore(
    path_parts=("config", "capture_ssl_proxying"),
    list_key="proxyings",
    empty_config={"proxyings": [], "index": 0},
)


def get_config_path():
    """获取 SSL 代理配置文件路径。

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


def get_proxyings():
    """获取所有 SSL 代理规则列表。

    Returns:
        list: proxyings 列表。
    """
    return STORE.get_rules()


def add_proxying(name, domains, mode=0, silent=False):
    """添加一条 SSL 代理规则。

    Args:
        name (str): 规则名称。
        domains (list): 域名列表。
        mode (int): 0 为拦截模式，1 为绕行模式。
        silent (bool): 是否显示绕行流量。

    Returns:
        dict: 新增的规则。
    """
    return STORE.add_rule({
        "name": name,
        "domains": domains,
        "mode": mode,
        "silent": silent,
    })


def delete_proxying(rule_id):
    """删除一条 SSL 代理规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    return STORE.delete_rule(rule_id)
