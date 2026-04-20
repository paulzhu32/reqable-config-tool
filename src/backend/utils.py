"""Reqable 配置修改工具 - 工具模块

该模块负责检测 Reqable 安装状态、进程管理和配置刷新。
"""
import os
import subprocess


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
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        output = result.stdout.strip()
        if output and output != "NOT_RUNNING":
            return {"running": True, "path": output}
        return {"running": False, "path": None}
    except Exception:
        return {"running": False, "path": None}


def stop_reqable():
    """停止 Reqable 进程。

    Returns:
        bool: 成功停止返回 True，否则返回 False。
    """
    try:
        subprocess.run(
            ["powershell.exe", "-Command", "Stop-Process -Name Reqable -Force -ErrorAction SilentlyContinue"],
            capture_output=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        return True
    except Exception:
        return False


def start_reqable(path=None):
    """启动 Reqable 应用。

    Args:
        path (str, optional): 指定启动路径。如果为 None，则尝试常见位置。

    Returns:
        bool: 成功启动返回 True，否则返回 False。
    """
    if path and os.path.exists(path):
        try:
            subprocess.Popen([path], shell=True)
            return True
        except Exception:
            return False

    possible_paths = [
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Reqable", "Reqable.exe"),
        os.path.join(os.environ.get("ProgramFiles", ""), "Reqable", "Reqable.exe"),
        os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Reqable", "Reqable.exe"),
    ]

    for p in possible_paths:
        if os.path.exists(p):
            try:
                subprocess.Popen([p], shell=True)
                return True
            except Exception:
                continue

    return False


def restart_reqable(path=None):
    """重启 Reqable 应用。

    Args:
        path (str, optional): 指定启动路径。

    Returns:
        tuple: (是否成功停止, 是否成功启动)
    """
    stopped = stop_reqable()
    if stopped:
        import time
        time.sleep(1)
    started = start_reqable(path)
    return (stopped, started)
