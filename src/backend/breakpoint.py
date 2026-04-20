"""Reqable 配置修改工具 - 断点配置模块

该模块负责读取、修改断点配置文件。
"""
import json
import uuid
import os


def get_config_path():
    """获取断点配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(
        appdata, "Reqable", "user", "0", "config", "capture_breakpoint"
    )

def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return os.path.exists(get_config_path())


def read_breakpoint_config():
    """读取断点配置文件。

    Returns:
        dict: 配置内容。
    """
    config_path = get_config_path()
    
    if not os.path.exists(config_path):
        return {"breakpoints": [], "isEnabled": False}
    
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_breakpoint_config(config):
    """写入断点配置文件。

    Args:
        config (dict): 配置内容。
    """
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)
    
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
    
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_breakpoints():
    """获取所有断点规则列表。

    Returns:
        list: breakpoints 列表。
    """
    config = read_breakpoint_config()
    return config.get("breakpoints", [])


def add_breakpoint():
    """添加一条断点规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    config = read_breakpoint_config()
    
    new_rule = {
        "id": str(uuid.uuid4()),
        "name": "Reqable Config Tool",
        "method": "",
        "url": "https://baidu.com",
        "wildcard": False,
        "isRequestEnabled": False,
        "isResponseEnabled": False,
        "isEnabled": False
    }
    
    config.setdefault("breakpoints", []).append(new_rule)
    write_breakpoint_config(config)
    return new_rule


def delete_breakpoint(rule_id):
    """删除一条断点规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    config = read_breakpoint_config()
    breakpoints = config.get("breakpoints", [])
    
    for i, rule in enumerate(breakpoints):
        if rule.get("id") == rule_id:
            breakpoints.pop(i)
            write_breakpoint_config(config)
            return True
    
    return False
