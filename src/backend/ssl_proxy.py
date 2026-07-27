"""Reqable 配置修改工具 - SSL 代理配置模块

该模块负责读取、修改 SSL 代理配置文件。
"""

import json
import os
import uuid


def get_config_path():
    """获取 SSL 代理配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(appdata, "Reqable", "config", "capture_ssl_proxying")

def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return os.path.exists(get_config_path())


def read_ssl_proxy_config():
    """读取 SSL 代理配置文件。

    Returns:
        dict: 配置内容，包含 proxyings 列表和 index。
    """
    config_path = get_config_path()

    if not os.path.exists(config_path):
        return {"proxyings": [], "index": 0}

    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_ssl_proxy_config(config):
    """写入 SSL 代理配置文件。

    Args:
        config (dict): 配置内容。
    """
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)

    if not os.path.exists(config_dir):
        os.makedirs(config_dir)

    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_proxyings():
    """获取所有 SSL 代理规则列表。

    Returns:
        list: proxyings 列表。
    """
    config = read_ssl_proxy_config()
    return config.get("proxyings", [])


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
    config = read_ssl_proxy_config()

    if isinstance(domains, str):
        domains = [domains]
    elif not isinstance(domains, (list, tuple)):
        domains = []

    new_rule = {
        "id": str(uuid.uuid4()),
        "name": str(name or ""),
        "domains": [str(domain) for domain in domains if str(domain).strip()],
        "mode": 1 if mode == 1 else 0,
        "silent": bool(silent),
    }

    config.setdefault("proxyings", []).append(new_rule)

    write_ssl_proxy_config(config)
    return new_rule


def delete_proxying(rule_id):
    """删除一条 SSL 代理规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    config = read_ssl_proxy_config()
    proxyings = config.get("proxyings", [])

    for i, rule in enumerate(proxyings):
        if rule.get("id") == rule_id:
            proxyings.pop(i)
            config["index"] = len(proxyings)
            write_ssl_proxy_config(config)
            return True

    return False
