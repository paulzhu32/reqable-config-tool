"""Reqable 配置修改工具 - 异常定义模块

该模块定义面向用户的异常类型，异常信息会通过 pywebview 传递到前端展示。
"""


class ConfigError(Exception):
    """配置读写过程中发生的、可直接展示给用户的错误。"""
