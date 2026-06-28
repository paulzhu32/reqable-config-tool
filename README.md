# Reqable 配置修改工具

一款用于突破 Reqable 社区版功能数量限制的桌面工具，通过修改 JSON 配置文件实现功能扩展。

---

## 功能特性

本工具支持修改以下 Reqable 社区版受限功能：

| 功能模块 | 社区版限制 | 突破后 |
|---------|-----------|--------|
| SSL 代理 | 4 条 | 无限制 |
| 重写规则 | 3 条 | 无限制 |
| 脚本 | 3 条 | 无限制 |
| 断点 | 3 条 | 无限制 |
| 网关 | 3 条 | 无限制 |
| 镜像 | 3 条 | 无限制 |
| 反向代理 | 3 条 | 无限制 |
| 二级代理 | 1 条 | 无限制 |
| 报告服务器 | 1 条 | 无限制 |
| 网络限制 | 1 条 | 无限制 |
| 搜索条件 | 2 条 | 10条 |

---

## 技术栈

- **后端引擎**: Python 3.9.13+
- **GUI 框架**: pywebview 4.0+
- **前端展现**: HTML5 + CSS3 + JavaScript
- **数据核心**: JSON 配置解析与序列化

---

## 项目结构

`
reqable-config-tool/
├── src/
│   ├── main.py                 # 应用主入口
│   ├── frontend/               # 前端资源
│   │   ├── index.html          # 主界面
│   │   ├── css/
│   │   │   └── style.css       # 样式文件
│   │   └── js/
│   │       └── main.js         # 前端逻辑
│   └── backend/                # 后端模块
│       ├── __init__.py         # 模块初始化
│       ├── utils.py            # 工具函数
│       ├── ssl_proxy.py        # SSL 代理配置
│       ├── rewrite.py          # 重写规则配置
│       ├── script.py           # 脚本配置
│       ├── breakpoint.py       # 断点配置
│       ├── gateway.py          # 网关配置
│       ├── mirror.py           # 镜像配置
│       ├── reverse_proxy.py    # 反向代理配置
│       ├── secondary_proxy.py  # 二级代理配置
│       ├── report_server.py    # 报告服务器配置
│       └── network_condition.py # 网络限制配置
├── requirements.txt            # Python 依赖
├── WebView2Setup.exe           # WebView2 运行时安装包
└── README.md                   # 项目说明
`

---

## 快速开始

### 环境要求

- Windows 10/11
- Python 3.9.13 或更高版本
- WebView2 运行时（已内置安装包）

### 安装依赖

`bash
pip install -r requirements.txt
`

### 运行程序

`bash
python src/main.py
`

### 首次运行

若系统未安装 WebView2 运行时，请先运行 WebView2Setup.exe 进行安装。

---

## 使用说明

1. **启动工具** - 运行 python src/main.py 启动图形界面
2. **关闭 Reqable** - 修改配置前需先关闭 Reqable 应用
3. **选择功能模块** - 在左侧面板选择要修改的功能类型
4. **添加/删除配置** - 通过界面操作添加或删除配置项
5. **重启 Reqable** - 修改完成后重新启动 Reqable 生效

---

## 注意事项

- 修改配置前请确保 Reqable 已关闭，否则配置可能被覆盖
- 配置文件位于 %APPDATA%\Reqable 目录
- 建议在修改前备份原始配置文件

---

## 许可证

本项目仅供学习研究使用，请勿用于商业用途。
