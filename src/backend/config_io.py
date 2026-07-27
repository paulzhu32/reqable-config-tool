"""Reqable 配置修改工具 - 配置文件读写模块

该模块统一封装配置文件的 JSON 读写，保证错误信息可追溯并向调用方传播。
"""
import json
import logging
import os
import tempfile

from .errors import ConfigError

logger = logging.getLogger(__name__)


def read_json_config(config_path, default):
    """读取 JSON 配置文件。

    Args:
        config_path (str): 配置文件路径。
        default (dict): 配置文件不存在时返回的默认配置。

    Returns:
        dict: 配置内容。

    Raises:
        ConfigError: 文件无法读取或内容不是合法的 JSON 对象。
    """
    if not os.path.exists(config_path):
        return default

    try:
        with open(config_path, "r", encoding="utf-8") as file:
            config = json.load(file)
    except json.JSONDecodeError as error:
        logger.exception("配置文件 JSON 解析失败: %s", config_path)
        raise ConfigError(
            f"配置文件格式错误，无法解析: {config_path} (第 {error.lineno} 行)"
        ) from error
    except OSError as error:
        logger.exception("配置文件读取失败: %s", config_path)
        raise ConfigError(f"配置文件读取失败: {config_path} ({error.strerror})") from error

    if not isinstance(config, dict):
        logger.error("配置文件内容不是 JSON 对象: %s", config_path)
        raise ConfigError(f"配置文件内容不是 JSON 对象: {config_path}")

    return config


def write_json_config(config_path, config):
    """原子写入 JSON 配置文件。

    先写入同目录的临时文件，成功后再替换目标文件，避免写入中断导致配置损坏。

    Args:
        config_path (str): 配置文件路径。
        config (dict): 配置内容。

    Raises:
        ConfigError: 目录创建失败或文件写入失败。
    """
    config_dir = os.path.dirname(config_path)

    try:
        os.makedirs(config_dir, exist_ok=True)
    except OSError as error:
        logger.exception("配置目录创建失败: %s", config_dir)
        raise ConfigError(f"配置目录创建失败: {config_dir} ({error.strerror})") from error

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=config_dir,
            prefix=os.path.basename(config_path) + ".",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            temp_path = temp_file.name
            json.dump(config, temp_file, indent=2, ensure_ascii=False)
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.replace(temp_path, config_path)
    except (OSError, TypeError, ValueError) as error:
        logger.exception("配置文件写入失败: %s", config_path)
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                logger.exception("临时配置文件清理失败: %s", temp_path)
        raise ConfigError(f"配置文件写入失败: {config_path} ({error})") from error
