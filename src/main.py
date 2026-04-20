"""Reqable 配置修改工具 - 主入口模块

该模块负责初始化 pywebview 窗口并启动应用程序。
"""
import webview
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.ssl_proxy import get_proxyings, add_proxying, delete_proxying
from backend.rewrite import get_rewrites, add_rewrite, delete_rewrite
from backend.script import get_scripts, add_script, delete_script
from backend.breakpoint import get_breakpoints, add_breakpoint, delete_breakpoint
from backend.gateway import get_gateways, add_gateway, delete_gateway
from backend.mirror import get_mirrors, add_mirror, delete_mirror
from backend.secondary_proxy import get_secondary_proxies, add_secondary_proxy, delete_secondary_proxy
from backend.reverse_proxy import get_reverse_proxies, add_reverse_proxy, delete_reverse_proxy
from backend.report_server import get_report_servers, add_report_server, delete_report_server
from backend.network_condition import get_network_conditions, add_network_condition, delete_network_condition
from backend.utils import (
    check_reqable_installed,
    check_reqable_running,
    stop_reqable,
    start_reqable,
    restart_reqable
)


class Api:
    """前后端通信 API 类。"""

    # Reqable 状态检测
    def check_installed(self):
        """检测 Reqable 是否已安装。"""
        return check_reqable_installed()

    def check_running(self):
        """检测 Reqable 是否正在运行。"""
        return check_reqable_running()

    def stop_reqable(self):
        """停止 Reqable 进程。"""
        return stop_reqable()

    def start_reqable(self):
        """启动 Reqable 应用。"""
        return start_reqable()

    def restart_reqable(self):
        """重启 Reqable 应用。"""
        return restart_reqable()

    # SSL 代理配置
    def get_proxyings(self):
        return get_proxyings()

    def add_proxying(self, name, domains, mode=0, silent=False):
        return add_proxying(name, domains, mode, silent)

    def delete_proxying(self, rule_id):
        return delete_proxying(rule_id)

    # 重写配置
    def get_rewrites(self):
        return get_rewrites()

    def add_rewrite(self):
        return add_rewrite()

    def delete_rewrite(self, rule_id):
        return delete_rewrite(rule_id)

    # 脚本配置
    def get_scripts(self):
        return get_scripts()

    def add_script(self):
        return add_script()

    def delete_script(self, rule_id):
        return delete_script(rule_id)

    # 断点配置
    def get_breakpoints(self):
        return get_breakpoints()

    def add_breakpoint(self):
        return add_breakpoint()

    def delete_breakpoint(self, rule_id):
        return delete_breakpoint(rule_id)

    # 网关配置
    def get_gateways(self):
        return get_gateways()

    def add_gateway(self):
        return add_gateway()

    def delete_gateway(self, rule_id):
        return delete_gateway(rule_id)

    # 镜像配置
    def get_mirrors(self):
        return get_mirrors()

    def add_mirror(self):
        return add_mirror()

    def delete_mirror(self, rule_id):
        return delete_mirror(rule_id)

    # 二级代理配置
    def get_secondary_proxies(self):
        return get_secondary_proxies()

    def add_secondary_proxy(self):
        return add_secondary_proxy()

    def delete_secondary_proxy(self, rule_id):
        return delete_secondary_proxy(rule_id)

    # 反向代理配置
    def get_reverse_proxies(self):
        return get_reverse_proxies()

    def add_reverse_proxy(self):
        return add_reverse_proxy()

    def delete_reverse_proxy(self, rule_id):
        return delete_reverse_proxy(rule_id)

    # 报告服务器配置
    def get_report_servers(self):
        return get_report_servers()

    def add_report_server(self):
        return add_report_server()

    def delete_report_server(self, rule_id):
        return delete_report_server(rule_id)

    # 网络限制配置
    def get_network_conditions(self):
        return get_network_conditions()

    def add_network_condition(self):
        return add_network_condition()

    def delete_network_condition(self, rule_id):
        return delete_network_condition(rule_id)


def get_frontend_path():
    """获取前端 HTML 文件路径。"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, "frontend", "index.html")


def main():
    """主函数，启动应用程序。"""
    html_path = get_frontend_path()
    api = Api()
    webview.create_window(
        title="Reqable 配置修改工具",
        url=f"file://{html_path}",
        width=900,
        height=800,
        resizable=True,
        min_size=(800, 600),
        js_api=api
    )
    webview.start(debug=True)
    # 测试

if __name__ == "__main__":
    main()

