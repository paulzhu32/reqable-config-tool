"""Reqable 配置修改工具 - 脚本配置模块

该模块负责读取、修改脚本配置文件。
"""
import json
import uuid
import os


def get_config_path():
    """获取脚本配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(
        appdata, "Reqable", "user", "0", "config", "capture_script"
    )

def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return os.path.exists(get_config_path())


def read_script_config():
    """读取脚本配置文件。

    Returns:
        dict: 配置内容。
    """
    config_path = get_config_path()
    
    if not os.path.exists(config_path):
        return {"scripts": [], "isEnabled": False}
    
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_script_config(config):
    """写入脚本配置文件。

    Args:
        config (dict): 配置内容。
    """
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)
    
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
    
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_scripts():
    """获取所有脚本规则列表。

    Returns:
        list: scripts 列表。
    """
    config = read_script_config()
    return config.get("scripts", [])


def add_script():
    """添加一条脚本规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    config = read_script_config()
    
    new_rule = {
        "id": str(uuid.uuid4()),
        "name": "Reqable Config Tool",
        "method": "",
        "url": "http://baidu.com",
        "wildcard": False,
        "isEnabled": False,
        "revision": 0
    }
    
    config.setdefault("scripts", []).append(new_rule)
    write_script_config(config)
    return new_rule


def delete_script(rule_id):
    """删除一条脚本规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    config = read_script_config()
    scripts = config.get("scripts", [])
    
    for i, rule in enumerate(scripts):
        if rule.get("id") == rule_id:
            scripts.pop(i)
            write_script_config(config)
            return True
    
    return False
