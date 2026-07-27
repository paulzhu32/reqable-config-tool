"""Reqable 配置修改工具 - 配置文件通用存取模块

该模块提供各功能配置模块共用的路径拼接、JSON 读写以及规则增删逻辑。
"""
import json
import os
import uuid


def get_reqable_path(*parts):
    """拼接 Reqable 数据目录下的路径。

    Args:
        *parts (str): 相对于 %APPDATA%\\Reqable 的路径片段。

    Returns:
        str: 绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(appdata, "Reqable", *parts)


def new_rule_id():
    """生成一个新的规则 ID。

    Returns:
        str: UUID 字符串。
    """
    return str(uuid.uuid4())


def read_json(path, default=None):
    """读取 JSON 文件。

    Args:
        path (str): 文件路径。
        default: 文件不存在时返回的默认值。

    Returns:
        文件内容，文件不存在时返回 default。
    """
    if not os.path.exists(path):
        return default

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path, data):
    """写入 JSON 文件，必要时创建所在目录。

    Args:
        path (str): 文件路径。
        data: 待写入内容。
    """
    directory = os.path.dirname(path)
    if not os.path.exists(directory):
        os.makedirs(directory)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


class RuleConfigStore:
    """按 ID 管理规则列表的配置文件存取器。

    Attributes:
        path_parts (tuple): 相对于 Reqable 数据目录的路径片段。
        list_key (str): 配置中规则列表对应的键名。
        empty_config (dict): 配置文件不存在时使用的默认内容。
    """

    def __init__(self, path_parts, list_key, empty_config):
        self.path_parts = tuple(path_parts)
        self.list_key = list_key
        self.empty_config = empty_config

    def get_config_path(self):
        """获取配置文件路径。

        Returns:
            str: 配置文件的绝对路径。
        """
        return get_reqable_path(*self.path_parts)

    def config_exists(self):
        """检测配置文件是否存在。

        Returns:
            bool: 存在返回 True，否则返回 False。
        """
        return os.path.exists(self.get_config_path())

    def read(self):
        """读取配置文件。

        Returns:
            dict: 配置内容，文件不存在时返回默认内容。
        """
        config = read_json(self.get_config_path(), None)
        if config is None:
            return dict(self.empty_config)
        return config

    def write(self, config):
        """写入配置文件。

        Args:
            config (dict): 配置内容。
        """
        write_json(self.get_config_path(), config)

    def get_rules(self):
        """获取所有规则列表。

        Returns:
            list: 规则列表。
        """
        return self.read().get(self.list_key, [])

    def add_rule(self, rule):
        """追加一条规则并写回配置文件。

        Args:
            rule (dict): 规则内容，缺少 id 时自动生成。

        Returns:
            dict: 新增的规则。
        """
        config = self.read()
        if "id" not in rule:
            rule = {"id": new_rule_id(), **rule}
        rules = config.setdefault(self.list_key, [])
        rules.append(rule)
        self._sync_index(config, rules)
        self.write(config)
        return rule

    def delete_rule(self, rule_id):
        """删除一条规则。

        Args:
            rule_id (str): 要删除的规则 ID。

        Returns:
            bool: 删除成功返回 True，未找到返回 False。
        """
        config = self.read()
        rules = config.get(self.list_key, [])

        for position, rule in enumerate(rules):
            if rule.get("id") == rule_id:
                rules.pop(position)
                self._sync_index(config, rules)
                self.write(config)
                return True

        return False

    def _sync_index(self, config, rules):
        """同步部分配置使用的 index 字段（规则数量）。

        Args:
            config (dict): 配置内容。
            rules (list): 规则列表。
        """
        if "index" in self.empty_config:
            config["index"] = len(rules)
