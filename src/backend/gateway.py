"""Reqable 配置修改工具 - 网关配置模块

该模块负责读取、修改网关配置文件。
"""
import json
import uuid
import os


def get_config_path():
    """获取网关配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(
        appdata, "Reqable", "user", "0", "config", "capture_gateway"
    )

def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return os.path.exists(get_config_path())


def read_gateway_config():
    """读取网关配置文件。

    Returns:
        dict: 配置内容。
    """
    config_path = get_config_path()
    
    if not os.path.exists(config_path):
        return {"gateways": [], "isEnabled": False}
    
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_gateway_config(config):
    """写入网关配置文件。

    Args:
        config (dict): 配置内容。
    """
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)
    
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
    
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_gateways():
    """获取所有网关规则列表。

    Returns:
        list: gateways 列表。
    """
    config = read_gateway_config()
    return config.get("gateways", [])


def add_gateway():
    """添加一条网关规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    config = read_gateway_config()
    
    new_rule = {
        "id": str(uuid.uuid4()),
        "name": "Reqable Config Tool",
        "method": "",
        "url": "http://baidu.com",
        "wildcard": True,
        "action": 0,
        "isEnabled": False
    }
    
    config.setdefault("gateways", []).append(new_rule)
    write_gateway_config(config)
    return new_rule


def delete_gateway(rule_id):
    """删除一条网关规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    config = read_gateway_config()
    gateways = config.get("gateways", [])
    
    for i, rule in enumerate(gateways):
        if rule.get("id") == rule_id:
            gateways.pop(i)
            write_gateway_config(config)
            return True
    
    return False
