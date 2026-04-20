"""Reqable 配置修改工具 - 重写配置模块

该模块负责读取、修改重写配置文件。
"""
import json
import uuid
import os


def get_config_path():
    """获取重写配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(
        appdata, "Reqable", "user", "0", "config", "capture_rewrite"
    )

def config_exists():
    """检测配置文件是否存在。

    Returns:
        bool: 存在返回 True，否则返回 False。
    """
    return os.path.exists(get_config_path())


def read_rewrite_config():
    """读取重写配置文件。

    Returns:
        dict: 配置内容。
    """
    config_path = get_config_path()
    
    if not os.path.exists(config_path):
        return {"rewrites": [], "isEnabled": False}
    
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_rewrite_config(config):
    """写入重写配置文件。

    Args:
        config (dict): 配置内容。
    """
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)
    
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
    
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


def get_rewrites():
    """获取所有重写规则列表。

    Returns:
        list: rewrites 列表。
    """
    config = read_rewrite_config()
    return config.get("rewrites", [])


def add_rewrite():
    """添加一条重写规则（使用默认配置）。

    Returns:
        dict: 新增的规则。
    """
    config = read_rewrite_config()
    
    new_rule = {
        "id": str(uuid.uuid4()),
        "name": "Reqable Config Tool",
        "method": "",
        "url": "https://baidu.com",
        "wildcard": True,
        "action": {
            "type": 0,
            "redirectUrl": "https://baidu.com",
            "preserveHost": False,
            "excludeUrl": "",
            "excludeWildcard": True
        },
        "isEnabled": False
    }
    
    config.setdefault("rewrites", []).append(new_rule)
    write_rewrite_config(config)
    return new_rule


def delete_rewrite(rule_id):
    """删除一条重写规则。

    Args:
        rule_id (str): 要删除的规则 ID。

    Returns:
        bool: 删除成功返回 True，未找到返回 False。
    """
    config = read_rewrite_config()
    rewrites = config.get("rewrites", [])
    
    for i, rule in enumerate(rewrites):
        if rule.get("id") == rule_id:
            rewrites.pop(i)
            write_rewrite_config(config)
            return True
    
    return False
