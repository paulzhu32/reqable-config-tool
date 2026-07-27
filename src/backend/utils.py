"""Reqable 配置修改工具 - 工具模块

该模块负责检测 Reqable 安装状态、进程管理和配置刷新。
"""
import logging
import os
import subprocess

from .errors import ConfigError

logger = logging.getLogger(__name__)

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def get_reqable_dir():
    """获取 Reqable 数据目录路径。

    Returns:
        str: Reqable 数据目录的绝对路径。
    """
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(appdata, "Reqable")


def check_reqable_installed():
    """检测 Reqable 是否已安装。

    检查 %APPDATA%\\Reqable 目录是否存在。

    Returns:
        bool: 已安装返回 True，否则返回 False。
    """
    reqable_dir = get_reqable_dir()
    return os.path.exists(reqable_dir)


def check_reqable_running():
    """检测 Reqable 进程是否正在运行，并返回进程路径。

    Returns:
        dict: {"running": bool, "path": str or None}
    """
    try:
        result = subprocess.run(
            ["powershell.exe", "-Command", "$p = Get-Process -Name Reqable -ErrorAction SilentlyContinue; if ($p) { $p.Path } else { 'NOT_RUNNING' }"],
            capture_output=True,
            text=True,
            creationflags=CREATE_NO_WINDOW
        )
    except OSError:
        logger.exception("检测 Reqable 进程失败: 无法启动 powershell.exe")
        return {"running": False, "path": None}

    if result.returncode != 0:
        logger.error(
            "检测 Reqable 进程失败: powershell 返回码 %s, 错误输出: %s",
            result.returncode,
            result.stderr.strip(),
        )
        return {"running": False, "path": None}

    output = result.stdout.strip()
    if output and output != "NOT_RUNNING":
        return {"running": True, "path": output}
    return {"running": False, "path": None}


def restart_reqable():
    """执行 restart.bat 重启 Reqable。

    Returns:
        bool: 成功执行返回 True。

    Raises:
        ConfigError: restart.bat 不存在，或启动失败。
    """
    appdata = os.environ.get("APPDATA", "")
    bat_path = os.path.join(appdata, "Reqable", "Reqable", "restart.bat")

    if not os.path.exists(bat_path):
        raise ConfigError(f"找不到 restart.bat 文件: {bat_path}")

    try:
        subprocess.Popen(
            ["cmd.exe", "/c", bat_path],
            creationflags=CREATE_NO_WINDOW
        )
    except OSError as error:
        logger.exception("重启 Reqable 失败: %s", bat_path)
        raise ConfigError(f"重启 Reqable 失败: {error}") from error

    return True
