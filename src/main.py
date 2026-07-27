"""Reqable 配置修改工具 - 主入口模块

该模块负责初始化 pywebview 窗口并启动应用程序。
"""
import logging
import os
import sys

import webview

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.ssl_proxy import get_proxyings, add_proxying, delete_proxying, config_exists as ssl_proxy_exists
from backend.rewrite import get_rewrites, add_rewrite, delete_rewrite, config_exists as rewrite_exists
from backend.script import get_scripts, add_script, delete_script, config_exists as script_exists
from backend.breakpoint import get_breakpoints, add_breakpoint, delete_breakpoint, config_exists as breakpoint_exists
from backend.gateway import get_gateways, add_gateway, delete_gateway, config_exists as gateway_exists
from backend.mirror import get_mirrors, add_mirror, delete_mirror, config_exists as mirror_exists
from backend.secondary_proxy import get_secondary_proxies, add_secondary_proxy, delete_secondary_proxy, config_exists as secondary_proxy_exists
from backend.reverse_proxy import get_reverse_proxies, add_reverse_proxy, delete_reverse_proxy, config_exists as reverse_proxy_exists
from backend.report_server import get_report_servers, add_report_server, delete_report_server, config_exists as report_server_exists
from backend.network_condition import get_network_conditions, add_network_condition, delete_network_condition, config_exists as network_condition_exists
from backend.capture_filter import get_capture_filters, add_capture_filter, delete_capture_filter, config_exists as capture_filter_exists
from backend.utils import restart_reqable

logger = logging.getLogger(__name__)


def setup_logging():
    """配置日志，同时输出到控制台和日志文件。

    日志文件位于 %APPDATA%\\ReqableConfigTool\\app.log，创建失败时仅输出到控制台。
    """
    handlers = [logging.StreamHandler()]
    log_dir = os.path.join(os.environ.get("APPDATA", ""), "ReqableConfigTool")
    log_file_error = None
    try:
        os.makedirs(log_dir, exist_ok=True)
        handlers.append(
            logging.FileHandler(os.path.join(log_dir, "app.log"), encoding="utf-8")
        )
    except OSError as error:
        log_file_error = error

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
    )

    if log_file_error is not None:
        logger.warning("日志文件创建失败，仅输出到控制台: %s (%s)", log_dir, log_file_error)


class Api:
    """前后端通信 API 类。"""

    def get_proxyings(self): return get_proxyings()
    def add_proxying(self, name, domains, mode=0, silent=False): return add_proxying(name, domains, mode, silent)
    def delete_proxying(self, rule_id): return delete_proxying(rule_id)

    def get_rewrites(self):
        """获取重写规则列表。

        Returns:
            list: 当前重写规则列表。
        """
        return get_rewrites()

    def add_rewrite(self, rewrite_type=0):
        """新增指定类型的重写规则。

        Args:
            rewrite_type (int): 重写类型。

        Returns:
            dict: 新增的重写规则。
        """
        return add_rewrite(rewrite_type)

    def delete_rewrite(self, rule_id):
        """删除重写规则。

        Args:
            rule_id (str): 规则 ID。

        Returns:
            bool: 删除结果。
        """
        return delete_rewrite(rule_id)

    def get_scripts(self): return get_scripts()
    def add_script(self): return add_script()
    def delete_script(self, rule_id): return delete_script(rule_id)

    def get_breakpoints(self): return get_breakpoints()
    def add_breakpoint(self): return add_breakpoint()
    def delete_breakpoint(self, rule_id): return delete_breakpoint(rule_id)

    def get_gateways(self): return get_gateways()
    def add_gateway(self): return add_gateway()
    def delete_gateway(self, rule_id): return delete_gateway(rule_id)

    def get_mirrors(self): return get_mirrors()
    def add_mirror(self): return add_mirror()
    def delete_mirror(self, rule_id): return delete_mirror(rule_id)

    def get_secondary_proxies(self): return get_secondary_proxies()
    def add_secondary_proxy(self): return add_secondary_proxy()
    def delete_secondary_proxy(self, rule_id): return delete_secondary_proxy(rule_id)

    def get_reverse_proxies(self): return get_reverse_proxies()
    def add_reverse_proxy(self): return add_reverse_proxy()
    def delete_reverse_proxy(self, rule_id): return delete_reverse_proxy(rule_id)

    def get_report_servers(self): return get_report_servers()
    def add_report_server(self): return add_report_server()
    def delete_report_server(self, rule_id): return delete_report_server(rule_id)

    def get_network_conditions(self): return get_network_conditions()
    def add_network_condition(self): return add_network_condition()
    def delete_network_condition(self, rule_id): return delete_network_condition(rule_id)

    def get_capture_filters(self): return get_capture_filters()
    def add_capture_filter(self): return add_capture_filter()
    def delete_capture_filter(self, filter_id): return delete_capture_filter(filter_id)

    def ssl_proxy_config_exists(self): return ssl_proxy_exists()
    def rewrite_config_exists(self): return rewrite_exists()
    def script_config_exists(self): return script_exists()
    def breakpoint_config_exists(self): return breakpoint_exists()
    def gateway_config_exists(self): return gateway_exists()
    def mirror_config_exists(self): return mirror_exists()
    def secondary_proxy_config_exists(self): return secondary_proxy_exists()
    def reverse_proxy_config_exists(self): return reverse_proxy_exists()
    def report_server_config_exists(self): return report_server_exists()
    def network_condition_config_exists(self): return network_condition_exists()
    def capture_filter_config_exists(self): return capture_filter_exists()

    def restart_reqable(self):
        """执行 restart.bat 重启 Reqable。

        Returns:
            bool: 成功执行返回 True。

        Raises:
            ConfigError: restart.bat 不存在，或启动失败。
        """
        return restart_reqable()


def get_frontend_path():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, "frontend", "index.html")


def check_reqable_installed():
    """检查 Reqable 是否已安装。

    Returns:
        bool: 已安装返回 True，否则返回 False。
    """
    appdata = os.environ.get("APPDATA", "")
    reqable_path = os.path.join(appdata, "Reqable")
    return os.path.exists(reqable_path)


def on_loaded():
    """页面加载完成后的回调函数，显示窗口。"""
    window = webview.windows[0]
    window.show()


def main():
    setup_logging()

    # 检查 Reqable 是否已安装
    if not check_reqable_installed():
        logger.error("未检测到 Reqable 安装目录，应用退出")
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "错误",
            "未检测到 Reqable 应用软件，本工具不可用。\n请先安装 Reqable 后再使用。"
        )
        return

    html_path = get_frontend_path()
    api = Api()
    webview.create_window(
        title="Reqable 配置修改工具",
        url=f"file://{html_path}",
        width=900,
        height=800,
        resizable=True,
        min_size=(800, 600),
        js_api=api,
        hidden=True
    )
    webview.start(on_loaded, debug=False)


if __name__ == "__main__":
    main()
