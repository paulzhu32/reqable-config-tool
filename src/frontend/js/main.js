/** Reqable 配置修改工具 - 前端脚本 */
const modalProxy = document.getElementById("modal-proxy");
const modalProxyClose = document.getElementById("modal-proxy-close");
const btnProxyCancel = document.getElementById("btn-proxy-cancel");
const btnProxyConfirm = document.getElementById("btn-proxy-confirm");
const inputName = document.getElementById("input-name");
const inputDomains = document.getElementById("input-domains");
const inputSilent = document.getElementById("input-silent");
const modalRewrite = document.getElementById("modal-rewrite");
const modalRewriteClose = document.getElementById("modal-rewrite-close");
const btnRewriteCancel = document.getElementById("btn-rewrite-cancel");
const btnRewriteConfirm = document.getElementById("btn-rewrite-confirm");
/* 右上角按钮 */
const btnRefreshConfig = document.getElementById("btn-refresh-config");
const btnRestartReqable = document.getElementById("btn-restart-reqable");

const rewriteTypeNameMap = {
  0: "重定向URL",
  1: "替换请求",
  2: "替换响应",
  3: "修改请求",
  4: "修改响应",
};

/** 展开规则列表所在的面板。

    Args:
        listEl: 规则列表容器元素。
*/
function expandPanel(listEl) {
  const panel = listEl.closest(".panel");
  if (!panel) return;
  panel.setAttribute("data-collapsed", "false");
  const collapseBtn = panel.querySelector(".btn-collapse");
  if (collapseBtn) collapseBtn.title = "折叠";
}

/** 滚动到新增项并高亮一秒后恢复。

    Args:
        listEl: 规则列表容器元素。
        ruleId: 新增规则的 ID。
*/
function scrollToAndHighlight(listEl, ruleId) {
  const panel = listEl.closest(".panel");
  if (panel && panel.getAttribute("data-collapsed") === "true") {
    expandPanel(listEl);
  }
  const item = listEl.querySelector(`.rule-item[data-id="${ruleId}"]`);
  if (!item) return;
  item.scrollIntoView({ behavior: "smooth", block: "center" });
  item.classList.add("highlight-new");
  setTimeout(function () {
    item.classList.remove("highlight-new");
  }, 1000);
}

/** 创建一个配置区块，统一处理列表渲染、加载、新增与删除。

    Args:
        options.listId: 规则列表容器元素 ID。
        options.addBtnId: 新增按钮元素 ID。
        options.api: 后端接口名称，包含 exists/get/add/del。
        options.details: 渲染规则详情的函数，返回 HTML 片段。
        options.onAdd: 可选，点击新增按钮时的自定义处理（如弹窗）。

    Returns:
        object: 包含 load、add、setup 方法的区块对象。
*/
function createRuleSection(options) {
  const listEl = document.getElementById(options.listId);
  const addBtnEl = document.getElementById(options.addBtnId);
  const details = options.details || (() => "");

  function render(rules) {
    if (!rules || rules.length === 0) {
      listEl.innerHTML = '<p class="empty">暂无规则</p>';
      return;
    }
    listEl.innerHTML = rules
      .map(
        (rule) =>
          `<div class="rule-item" data-id="${rule.id}"><div class="rule-info"><div class="rule-name">${rule.name || "未命名"}</div>${details(rule)}</div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`,
      )
      .join("");
  }

  async function load() {
    try {
      render(await pywebview.api[options.api.get]());
    } catch (e) {
      listEl.innerHTML = '<p class="empty">加载失败</p>';
    }
  }

  /** 新增一条规则。

      Args:
          createRule: 可选，自定义的新增逻辑，需返回新规则。
  */
  async function add(createRule) {
    try {
      const newRule = createRule
        ? await createRule()
        : await pywebview.api[options.api.add]();
      await load();
      scrollToAndHighlight(listEl, newRule.id);
    } catch (e) {
      alert("添加失败");
    }
  }

  async function remove(ruleId) {
    if (!confirm("确定删除?")) return;
    try {
      await pywebview.api[options.api.del](ruleId);
      await load();
    } catch (e) {
      alert("删除失败");
    }
  }

  /** 检测配置文件是否存在，存在则加载列表，否则禁用新增按钮。 */
  async function setup() {
    try {
      const exists = await pywebview.api[options.api.exists]();
      if (!exists) {
        expandPanel(listEl);
        addBtnEl.disabled = true;
        addBtnEl.title = "请先在 Reqable 中手动添加一次该配置";
        addBtnEl.classList.add("btn-disabled");
        listEl.innerHTML =
          '<p class="empty">配置文件不存在，请先在 Reqable 中手动添加一次该配置</p>';
        return false;
      }
    } catch (e) {
      await load();
      return true;
    }
    await load();
    return true;
  }

  listEl.addEventListener("click", function (event) {
    const deleteBtn = event.target.closest('[data-action="delete"]');
    if (!deleteBtn) return;
    remove(deleteBtn.closest(".rule-item").dataset.id);
  });
  addBtnEl.addEventListener(
    "click",
    options.onAdd ? options.onAdd : () => add(),
  );

  return { load, add, setup };
}

function showProxyModal() {
  modalProxy.classList.add("show");
  inputName.value = "";
  inputDomains.value = "";
  inputSilent.checked = false;
  document.querySelector('input[name="mode"][value="0"]').checked = true;
  inputName.focus();
}

function hideProxyModal() {
  modalProxy.classList.remove("show");
}

function showRewriteModal() {
  modalRewrite.classList.add("show");
  document.querySelector('input[name="rewrite-type"][value="0"]').checked =
    true;
}

function hideRewriteModal() {
  modalRewrite.classList.remove("show");
}

function getRewriteTypeName(rule) {
  const rewriteType = rule?.action?.type;
  return rewriteTypeNameMap[rewriteType] || `未知类型(${rewriteType})`;
}

function getRewriteDetail(rule) {
  const action = rule?.action || {};
  const rewriteType = action.type;

  if (rewriteType === 0) {
    return `重定向: ${action.redirectUrl || ""}`;
  }
  if (rewriteType === 1) {
    const method = action.method || "GET";
    const path = action.path || "/";
    return `请求模板: ${method} ${path}`;
  }
  if (rewriteType === 2) {
    const code = action.code ?? 200;
    return `响应模板: 状态码 ${code}`;
  }
  if (rewriteType === 3 || rewriteType === 4) {
    const modifyCount = Array.isArray(action.modifies)
      ? action.modifies.length
      : 0;
    return `修改项: ${modifyCount} 条`;
  }

  return "未识别的重写方式";
}

function renderRewriteDetails(rule) {
  const method = rule.method || "全部方法";
  const wildcardText = rule.wildcard ? "通配" : "精准";
  const enabledText = rule.isEnabled ? "已启用" : "未启用";
  const tagClass = rule.isEnabled ? "tag-enabled" : "tag-disabled";
  return `<div class="rule-meta">类型: ${getRewriteTypeName(rule)} | 方法: ${method} | 匹配: ${wildcardText}</div><div class="rule-url">目标: ${rule.url}</div><div class="rule-redirect">${getRewriteDetail(rule)}</div><div class="rule-tags"><span class="tag ${tagClass}">${enabledText}</span></div>`;
}

const sections = [
  createRuleSection({
    listId: "proxy-list",
    addBtnId: "btn-add-proxy",
    api: {
      exists: "ssl_proxy_config_exists",
      get: "get_proxyings",
      add: "add_proxying",
      del: "delete_proxying",
    },
    details: (rule) => `<div class="rule-url">${rule.domains.join(", ")}</div>`,
    onAdd: showProxyModal,
  }),
  createRuleSection({
    listId: "rewrite-list",
    addBtnId: "btn-add-rewrite",
    api: {
      exists: "rewrite_config_exists",
      get: "get_rewrites",
      add: "add_rewrite",
      del: "delete_rewrite",
    },
    details: renderRewriteDetails,
    onAdd: showRewriteModal,
  }),
  createRuleSection({
    listId: "script-list",
    addBtnId: "btn-add-script",
    api: {
      exists: "script_config_exists",
      get: "get_scripts",
      add: "add_script",
      del: "delete_script",
    },
    details: (rule) => `<div class="rule-url">路径: ${rule.url}</div>`,
  }),
  createRuleSection({
    listId: "breakpoint-list",
    addBtnId: "btn-add-breakpoint",
    api: {
      exists: "breakpoint_config_exists",
      get: "get_breakpoints",
      add: "add_breakpoint",
      del: "delete_breakpoint",
    },
    details: (rule) => `<div class="rule-url">URL: ${rule.url}</div>`,
  }),
  createRuleSection({
    listId: "gateway-list",
    addBtnId: "btn-add-gateway",
    api: {
      exists: "gateway_config_exists",
      get: "get_gateways",
      add: "add_gateway",
      del: "delete_gateway",
    },
    details: (rule) => `<div class="rule-url">URL: ${rule.url}</div>`,
  }),
  createRuleSection({
    listId: "mirror-list",
    addBtnId: "btn-add-mirror",
    api: {
      exists: "mirror_config_exists",
      get: "get_mirrors",
      add: "add_mirror",
      del: "delete_mirror",
    },
    details: (rule) =>
      `<div class="rule-url">模式: ${rule.pattern}</div><div class="rule-redirect">替换: ${rule.replacement}</div>`,
  }),
  createRuleSection({
    listId: "secondary-proxy-list",
    addBtnId: "btn-add-secondary-proxy",
    api: {
      exists: "secondary_proxy_config_exists",
      get: "get_secondary_proxies",
      add: "add_secondary_proxy",
      del: "delete_secondary_proxy",
    },
    details: (rule) => `<div class="rule-url">${rule.host}:${rule.port}</div>`,
  }),
  createRuleSection({
    listId: "reverse-proxy-list",
    addBtnId: "btn-add-reverse-proxy",
    api: {
      exists: "reverse_proxy_config_exists",
      get: "get_reverse_proxies",
      add: "add_reverse_proxy",
      del: "delete_reverse_proxy",
    },
    details: (rule) =>
      `<div class="rule-url">本地端口: ${rule.localPort}</div><div class="rule-redirect">代理: ${rule.remoteHost}:${rule.remotePort}</div>`,
  }),
  createRuleSection({
    listId: "report-server-list",
    addBtnId: "btn-add-report-server",
    api: {
      exists: "report_server_config_exists",
      get: "get_report_servers",
      add: "add_report_server",
      del: "delete_report_server",
    },
    details: (rule) =>
      `<div class="rule-url">目标: ${rule.pattern}</div><div class="rule-redirect">URL: ${rule.url}</div>`,
  }),
  createRuleSection({
    listId: "network-condition-list",
    addBtnId: "btn-add-network-condition",
    api: {
      exists: "network_condition_config_exists",
      get: "get_network_conditions",
      add: "add_network_condition",
      del: "delete_network_condition",
    },
    details: (rule) => `<div class="rule-url">端点: ${rule.endpoint}</div>`,
  }),
  createRuleSection({
    listId: "capture-filter-list",
    addBtnId: "btn-add-capture-filter",
    api: {
      exists: "capture_filter_config_exists",
      get: "get_capture_filters",
      add: "add_capture_filter",
      del: "delete_capture_filter",
    },
    details: (rule) =>
      `<div class="rule-url">搜索条件: ${rule.condition_count} 条</div>`,
  }),
];

const proxySection = sections[0];
const rewriteSection = sections[1];

/** 从弹窗读取参数并新增 SSL 代理规则。 */
async function addProxyRule() {
  const name = inputName.value.trim();
  const domains = inputDomains.value.trim();
  const mode = parseInt(
    document.querySelector('input[name="mode"]:checked').value,
  );
  const silent = inputSilent.checked;
  if (!domains) {
    alert("请输入域名");
    return;
  }
  await proxySection.add(async () => {
    const newRule = await pywebview.api.add_proxying(
      name,
      domains
        .split(",")
        .map((x) => x.trim())
        .filter((x) => x),
      mode,
      silent,
    );
    hideProxyModal();
    return newRule;
  });
}

/** 从弹窗读取重写方式并新增重写规则。 */
async function addRewriteRule() {
  await rewriteSection.add(async () => {
    const rewriteType = parseInt(
      document.querySelector('input[name="rewrite-type"]:checked').value,
      10,
    );
    const newRule = await pywebview.api.add_rewrite(rewriteType);
    hideRewriteModal();
    return newRule;
  });
}

modalProxyClose.addEventListener("click", hideProxyModal);
btnProxyCancel.addEventListener("click", hideProxyModal);
btnProxyConfirm.addEventListener("click", addProxyRule);
modalRewriteClose.addEventListener("click", hideRewriteModal);
btnRewriteCancel.addEventListener("click", hideRewriteModal);
btnRewriteConfirm.addEventListener("click", addRewriteRule);
modalProxy.addEventListener("click", function (e) {
  if (e.target === modalProxy) hideProxyModal();
});
modalRewrite.addEventListener("click", function (e) {
  if (e.target === modalRewrite) hideRewriteModal();
});
document.addEventListener("DOMContentLoaded", function () {
  console.log("Reqable Config Tool 已启动");
});

window.addEventListener("pywebviewready", async function () {
  for (const section of sections) {
    await section.setup();
  }
});

/* 折叠功能 */
function initCollapse() {
  document.querySelectorAll(".btn-collapse").forEach(function (btn) {
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      const panel = this.closest(".panel");
      const isCollapsed = panel.getAttribute("data-collapsed") === "true";
      panel.setAttribute("data-collapsed", isCollapsed ? "false" : "true");
      this.title = isCollapsed ? "折叠" : "展开";
    });
  });
}
initCollapse();

/* 右上角按钮功能 */

/** 刷新所有配置。
    重新加载所有规则列表。
*/
async function refreshAllConfigs() {
  btnRefreshConfig.disabled = true;
  btnRefreshConfig.textContent = "刷新中...";
  try {
    await Promise.all([
      ...sections.map((section) => section.load()),
      new Promise((resolve) => setTimeout(resolve, 500)),
    ]);
  } catch (e) {
    console.error("刷新配置失败:", e);
  }
  btnRefreshConfig.disabled = false;
  btnRefreshConfig.textContent = "刷新配置";
}

/** 重启 Reqable 应用。
 */
async function restartReqableApp() {
  if (!confirm("确定要重启 Reqable 吗？")) {
    return;
  }
  btnRestartReqable.disabled = true;
  btnRestartReqable.textContent = "重启中...";
  try {
    const result = await pywebview.api.restart_reqable();
    if (!result) {
      alert("重启失败：找不到 restart.bat 文件");
    }
  } catch (e) {
    alert("重启失败: " + e);
  }
  btnRestartReqable.disabled = false;
  btnRestartReqable.textContent = "重启 Reqable";
}

btnRefreshConfig.addEventListener("click", refreshAllConfigs);
btnRestartReqable.addEventListener("click", restartReqableApp);
