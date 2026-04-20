/** Reqable 配置修改工具 - 前端主逻辑 */

// 配置类型映射
const CONFIG_TYPES = {
    ssl_proxy: { listId: 'proxy-list', getApi: 'get_proxyings', addApi: 'add_proxying', deleteApi: 'delete_proxying' },
    rewrite: { listId: 'rewrite-list', getApi: 'get_rewrites', addApi: 'add_rewrite', deleteApi: 'delete_rewrite' },
    script: { listId: 'script-list', getApi: 'get_scripts', addApi: 'add_script', deleteApi: 'delete_script' },
    breakpoint: { listId: 'breakpoint-list', getApi: 'get_breakpoints', addApi: 'add_breakpoint', deleteApi: 'delete_breakpoint' },
    gateway: { listId: 'gateway-list', getApi: 'get_gateways', addApi: 'add_gateway', deleteApi: 'delete_gateway' },
    mirror: { listId: 'mirror-list', getApi: 'get_mirrors', addApi: 'add_mirror', deleteApi: 'delete_mirror' },
    secondary_proxy: { listId: 'secondary-proxy-list', getApi: 'get_secondary_proxies', addApi: 'add_secondary_proxy', deleteApi: 'delete_secondary_proxy' },
    reverse_proxy: { listId: 'reverse-proxy-list', getApi: 'get_reverse_proxies', addApi: 'add_reverse_proxy', deleteApi: 'delete_reverse_proxy' },
    report_server: { listId: 'report-server-list', getApi: 'get_report_servers', addApi: 'add_report_server', deleteApi: 'delete_report_server' },
    network_condition: { listId: 'network-condition-list', getApi: 'get_network_conditions', addApi: 'add_network_condition', deleteApi: 'delete_network_condition' }
};

// 初始化应用
document.addEventListener('DOMContentLoaded', async () => {
    await checkReqableStatus();
    await checkReqableRunning();
    await loadAllConfigs();
    bindEvents();
});

// 检测 Reqable 安装状态
async function checkReqableStatus() {
    const statusEl = document.getElementById('reqable-status');
    try {
        const installed = await pywebview.api.check_installed();
        statusEl.textContent = installed ? 'Reqable: 已安装' : 'Reqable: 未安装';
        statusEl.className = installed ? 'status-item status-ok' : 'status-item status-error';
    } catch (e) {
        statusEl.textContent = 'Reqable: 检测失败';
        statusEl.className = 'status-item status-error';
    }
}

// 检测 Reqable 运行状态
async function checkReqableRunning() {
    const statusEl = document.getElementById('running-status');
    try {
        const running = await pywebview.api.check_running();
        statusEl.textContent = running ? '运行状态: 运行中' : '运行状态: 未运行';
        statusEl.className = running ? 'status-item status-ok' : 'status-item status-warning';
    } catch (e) {
        statusEl.textContent = '运行状态: 检测失败';
        statusEl.className = 'status-item status-error';
    }
}

// 加载所有配置
async function loadAllConfigs() {
    for (const [type, config] of Object.entries(CONFIG_TYPES)) {
        await loadConfig(type);
    }
}

// 加载单个配置
async function loadConfig(type) {
    const config = CONFIG_TYPES[type];
    const listEl = document.getElementById(config.listId);
    try {
        const rules = await pywebview.api[config.getApi]();
        renderRules(listEl, rules, type);
    } catch (e) {
        listEl.innerHTML = '<p class="error">加载失败</p>';
    }
}

// 渲染规则列表
function renderRules(listEl, rules, type) {
    if (!rules || rules.length === 0) {
        listEl.innerHTML = '<p class="empty">暂无配置</p>';
        return;
    }
    listEl.innerHTML = rules.map(rule => 
        '<div class="rule-item" data-id="' + rule.id + '">' +
            '<div class="rule-info">' +
                '<span class="rule-name">' + escapeHtml(rule.name || '未命名') + '</span>' +
                (rule.domains ? '<span class="rule-domains">' + escapeHtml(rule.domains.join(', ')) + '</span>' : '') +
            '</div>' +
            '<div class="rule-actions">' +
                '<button class="btn btn-danger btn-sm" onclick="deleteRule(\'' + type + '\', \'' + rule.id + '\')">删除</button>' +
            '</div>' +
        '</div>'
    ).join('');
}

// 删除规则
async function deleteRule(type, ruleId) {
    if (!confirm('确定要删除此规则吗？')) return;
    const config = CONFIG_TYPES[type];
    try {
        await pywebview.api[config.deleteApi](ruleId);
        await loadConfig(type);
    } catch (e) {
        alert('删除失败: ' + e.message);
    }
}

// 绑定事件
function bindEvents() {
    document.getElementById('btn-refresh').addEventListener('click', async () => {
        await loadAllConfigs();
        await checkReqableRunning();
    });
    document.getElementById('btn-stop').addEventListener('click', async () => {
        const result = await pywebview.api.stop_reqable();
        if (result) {
            await checkReqableRunning();
            alert('Reqable 已停止');
        } else {
            alert('停止失败');
        }
    });
    document.getElementById('btn-restart').addEventListener('click', async () => {
        const result = await pywebview.api.restart_reqable();
        if (result && result[1]) {
            await checkReqableRunning();
            alert('Reqable 已重启');
        } else {
            alert('重启失败');
        }
    });
    document.getElementById('btn-add-proxy').addEventListener('click', () => {
        openModal('modal-proxy');
    });
    document.getElementById('modal-proxy-close').addEventListener('click', () => {
        closeModal('modal-proxy');
    });
    document.getElementById('btn-proxy-cancel').addEventListener('click', () => {
        closeModal('modal-proxy');
    });
    document.getElementById('btn-proxy-confirm').addEventListener('click', async () => {
        await addProxyRule();
    });
    bindAddButtons();
}

// 绑定新增按钮
function bindAddButtons() {
    const buttonMap = {
        'btn-add-rewrite': 'rewrite',
        'btn-add-script': 'script',
        'btn-add-breakpoint': 'breakpoint',
        'btn-add-gateway': 'gateway',
        'btn-add-mirror': 'mirror',
        'btn-add-secondary-proxy': 'secondary_proxy',
        'btn-add-reverse-proxy': 'reverse_proxy',
        'btn-add-report-server': 'report_server',
        'btn-add-network-condition': 'network_condition'
    };
    for (const [btnId, type] of Object.entries(buttonMap)) {
        document.getElementById(btnId).addEventListener('click', async () => {
            await addSimpleRule(type);
        });
    }
}

// 添加简单规则
async function addSimpleRule(type) {
    const config = CONFIG_TYPES[type];
    try {
        await pywebview.api[config.addApi]();
        await loadConfig(type);
    } catch (e) {
        alert('添加失败: ' + e.message);
    }
}

// 添加 SSL 代理规则
async function addProxyRule() {
    const name = document.getElementById('input-name').value.trim();
    const domainsStr = document.getElementById('input-domains').value.trim();
    const mode = parseInt(document.querySelector('input[name="mode"]:checked').value);
    const silent = document.getElementById('input-silent').checked;
    if (!name || !domainsStr) {
        alert('请填写名称和域名');
        return;
    }
    const domains = domainsStr.split(',').map(d => d.trim()).filter(d => d);
    try {
        await pywebview.api.add_proxying(name, domains, mode, silent);
        await loadConfig('ssl_proxy');
        closeModal('modal-proxy');
        clearProxyForm();
    } catch (e) {
        alert('添加失败: ' + e.message);
    }
}

// 清空表单
function clearProxyForm() {
    document.getElementById('input-name').value = '';
    document.getElementById('input-domains').value = '';
    document.querySelector('input[name="mode"][value="0"]').checked = true;
    document.getElementById('input-silent').checked = false;
}

// 打开弹窗
function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

// 关闭弹窗
function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// 折叠面板
function togglePanel(headerEl) {
    const panel = headerEl.parentElement;
    panel.classList.toggle('collapsed');
}

// HTML 转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
