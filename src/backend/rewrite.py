"""Reqable 配置修改工具 - 重写配置模块。

该模块负责读取、修改重写配置文件，并根据不同重写方式生成默认规则。
"""

import json
import os
import uuid

REWRITE_TYPE_REDIRECT_URL = 0
REWRITE_TYPE_REPLACE_REQUEST = 1
REWRITE_TYPE_REPLACE_RESPONSE = 2
REWRITE_TYPE_MODIFY_REQUEST = 3
REWRITE_TYPE_MODIFY_RESPONSE = 4


def get_config_path():
    """获取重写配置文件路径。

    Returns:
        str: 配置文件的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(appdata, "Reqable", "user", "0", "config", "capture_rewrite")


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

    with open(config_path, "r", encoding="utf-8") as file:
        return json.load(file)


def write_rewrite_config(config):
    """写入重写配置文件。

    Args:
        config (dict): 配置内容。

    Returns:
        None: 无返回值。
    """
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)

    if not os.path.exists(config_dir):
        os.makedirs(config_dir)

    with open(config_path, "w", encoding="utf-8") as file:
        json.dump(config, file, indent=2, ensure_ascii=False)


def get_rewrites():
    """获取所有重写规则列表。

    Returns:
        list: rewrites 列表。
    """
    config = read_rewrite_config()
    return config.get("rewrites", [])


def get_rewrite_name(rewrite_type):
    """根据重写类型返回默认名称。

    Args:
        rewrite_type (int): 重写类型。

    Returns:
        str: 默认规则名称。
    """
    names = {
        REWRITE_TYPE_REDIRECT_URL: "重定向URL",
        REWRITE_TYPE_REPLACE_REQUEST: "替换请求",
        REWRITE_TYPE_REPLACE_RESPONSE: "替换响应",
        REWRITE_TYPE_MODIFY_REQUEST: "修改请求",
        REWRITE_TYPE_MODIFY_RESPONSE: "修改响应",
    }
    return names.get(rewrite_type, "重定向URL")


def normalize_rewrite_type(rewrite_type):
    """标准化重写类型。

    Args:
        rewrite_type (int | str | None): 原始重写类型值。

    Returns:
        int: 合法的重写类型，非法值回退为重定向 URL。
    """
    try:
        normalized_type = int(rewrite_type)
    except (TypeError, ValueError):
        return REWRITE_TYPE_REDIRECT_URL

    valid_types = {
        REWRITE_TYPE_REDIRECT_URL,
        REWRITE_TYPE_REPLACE_REQUEST,
        REWRITE_TYPE_REPLACE_RESPONSE,
        REWRITE_TYPE_MODIFY_REQUEST,
        REWRITE_TYPE_MODIFY_RESPONSE,
    }
    if normalized_type not in valid_types:
        return REWRITE_TYPE_REDIRECT_URL
    return normalized_type


def build_replace_request_action():
    """构造替换请求动作配置。

    Returns:
        dict: 动作配置。
    """
    return {
        "type": REWRITE_TYPE_REPLACE_REQUEST,
        "method": "GET",
        "path": "/",
        "headers": [
            {"key": "User-Agent", "value": "Reqable/3.0.39"},
            {"key": "Accept", "value": "*/*"},
        ],
        "body": {"type": 1, "payload": ""},
        "requestLineEnabled": False,
        "headersEnabled": False,
        "bodyEnabled": False,
    }


def build_replace_response_action():
    """构造替换响应动作配置。

    Returns:
        dict: 动作配置。
    """
    return {
        "type": REWRITE_TYPE_REPLACE_RESPONSE,
        "code": 200,
        "headers": [{"key": "Date", "value": "Sun, 28 Jun 2026 16:27:43 GMT"}],
        "body": {"type": 1, "payload": ""},
        "statusLineEnabled": False,
        "headersEnabled": False,
        "bodyEnabled": False,
    }


def build_redirect_url_action():
    """构造重定向 URL 动作配置。

    Returns:
        dict: 动作配置。
    """
    return {
        "type": REWRITE_TYPE_REDIRECT_URL,
        "redirectUrl": "http://127.0.0.1",
        "preserveHost": False,
        "excludeUrl": "",
        "excludeWildcard": True,
    }


def build_modify_action(action_type):
    """构造修改请求或修改响应动作配置。

    Args:
        action_type (int): 动作类型，支持 3 和 4。

    Returns:
        dict: 动作配置。
    """
    return {
        "type": action_type,
        "modifies": [],
        "modifyQueryTemplate": None,
        "modifyHeaderTemplate": None,
        "modifyBodyTemplate": None,
    }


def build_rewrite_action(rewrite_type):
    """根据重写类型构造默认动作配置。

    Args:
        rewrite_type (int): 重写类型。

    Returns:
        dict: 动作配置。
    """
    action_builders = {
        REWRITE_TYPE_REDIRECT_URL: build_redirect_url_action,
        REWRITE_TYPE_REPLACE_REQUEST: build_replace_request_action,
        REWRITE_TYPE_REPLACE_RESPONSE: build_replace_response_action,
        REWRITE_TYPE_MODIFY_REQUEST: (
            lambda: build_modify_action(REWRITE_TYPE_MODIFY_REQUEST)
        ),
        REWRITE_TYPE_MODIFY_RESPONSE: (
            lambda: build_modify_action(REWRITE_TYPE_MODIFY_RESPONSE)
        ),
    }
    return action_builders[rewrite_type]()


def build_rewrite_rule(rewrite_type):
    """根据重写类型构造完整默认规则。

    Args:
        rewrite_type (int): 重写类型。

    Returns:
        dict: 默认规则配置。
    """
    return {
        "id": str(uuid.uuid4()),
        "name": get_rewrite_name(rewrite_type),
        "method": "",
        "url": "https://baidu.com",
        "wildcard": True,
        "action": build_rewrite_action(rewrite_type),
        "isEnabled": False,
    }


def add_rewrite(rewrite_type=REWRITE_TYPE_REDIRECT_URL):
    """添加一条重写规则。

    Args:
        rewrite_type (int | str): 重写类型。

    Returns:
        dict: 新增的规则。
    """
    config = read_rewrite_config()
    normalized_type = normalize_rewrite_type(rewrite_type)
    new_rule = build_rewrite_rule(normalized_type)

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

    for index, rule in enumerate(rewrites):
        if rule.get("id") == rule_id:
            rewrites.pop(index)
            write_rewrite_config(config)
            return True

    return False
