/** Reqable 配置修改工具 - 前端脚本 */
const proxyList = document.getElementById("proxy-list");
const btnAddProxy = document.getElementById("btn-add-proxy");
const modalProxy = document.getElementById("modal-proxy");
const modalProxyClose = document.getElementById("modal-proxy-close");
const btnProxyCancel = document.getElementById("btn-proxy-cancel");
const btnProxyConfirm = document.getElementById("btn-proxy-confirm");
const inputName = document.getElementById("input-name");
const inputDomains = document.getElementById("input-domains");
const inputSilent = document.getElementById("input-silent");
const rewriteList = document.getElementById("rewrite-list");
const btnAddRewrite = document.getElementById("btn-add-rewrite");
const modalRewrite = document.getElementById("modal-rewrite");
const modalRewriteClose = document.getElementById("modal-rewrite-close");
const btnRewriteCancel = document.getElementById("btn-rewrite-cancel");
const btnRewriteConfirm = document.getElementById("btn-rewrite-confirm");
const scriptList = document.getElementById("script-list");
const btnAddScript = document.getElementById("btn-add-script");
const breakpointList = document.getElementById("breakpoint-list");
const btnAddBreakpoint = document.getElementById("btn-add-breakpoint");
const gatewayList = document.getElementById("gateway-list");
const btnAddGateway = document.getElementById("btn-add-gateway");
const mirrorList = document.getElementById("mirror-list");
const btnAddMirror = document.getElementById("btn-add-mirror");
const secondaryProxyList = document.getElementById("secondary-proxy-list");
const btnAddSecondaryProxy = document.getElementById("btn-add-secondary-proxy");
const reverseProxyList = document.getElementById("reverse-proxy-list");
const btnAddReverseProxy = document.getElementById("btn-add-reverse-proxy");
const reportServerList = document.getElementById("report-server-list");
const btnAddReportServer = document.getElementById("btn-add-report-server");
const networkConditionList = document.getElementById("network-condition-list");
const btnAddNetworkCondition = document.getElementById(
  "btn-add-network-condition",
);
const btnAddCaptureFilter = document.getElementById("btn-add-capture-filter");
const captureFilterList = document.getElementById("capture-filter-list");
/* 右上角按钮 */
const btnRefreshConfig = document.getElementById("btn-refresh-config");
const btnRestartReqable = document.getElementById("btn-restart-reqable");

/* 存储检测到的 Reqable 进程路径 */
let reqableProcessPath = null;
const rewriteTypeNameMap = {
  0: "重定向URL",
  1: "替换请求",
  2: "替换响应",
  3: "修改请求",
  4: "修改响应",
};
const HTML_ESCAPE_MAP = {
  "&": "&amp;",
  "<": "&lt;",
  ">": "&gt;",
  '"': "&quot;",
  "'": "&#39;",
};

/** 转义 HTML 特殊字符，防止配置内容注入脚本。

    Args:
        value: 任意待展示的值。

    Returns:
        string: 转义后的文本。
*/
function escapeHtml(value) {
  if (value === null || value === undefined) return "";
  return String(value).replace(/[&<>"']/g, (ch) => HTML_ESCAPE_MAP[ch]);
}

/** 为规则列表绑定删除事件委托。

    Args:
        listEl: 规则列表容器元素。
        handler: 接收规则 ID 的删除处理函数。
*/
function bindDeleteAction(listEl, handler) {
  if (!listEl) return;
  listEl.addEventListener("click", function (e) {
    const btn = e.target.closest('[data-action="delete"]');
    if (!btn || !listEl.contains(btn)) return;
    const item = btn.closest(".rule-item");
    if (item) handler(item.getAttribute("data-id"));
  });
}

/** 滚动到新增项并高亮一秒后恢复。

    Args:
        listEl: 规则列表容器元素。
        ruleId: 新增规则的 ID。
*/
function scrollToAndHighlight(listEl, ruleId) {
  const panel = listEl.closest(".panel");
  if (panel && panel.getAttribute("data-collapsed") === "true") {
    panel.setAttribute("data-collapsed", "false");
    const collapseBtn = panel.querySelector(".btn-collapse");
    if (collapseBtn) collapseBtn.title = "折叠";
  }
  const item = listEl.querySelector(
    `.rule-item[data-id="${CSS.escape(String(ruleId))}"]`,
  );
  if (!item) return;
  item.scrollIntoView({ behavior: "smooth", block: "center" });
  item.classList.add("highlight-new");
  setTimeout(function () {
    item.classList.remove("highlight-new");
  }, 1000);
}

function renderProxyRules(r) {
  if (!r || r.length === 0) {
    proxyList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">${escapeHtml((r2.domains || []).join(", "))}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  proxyList.innerHTML = h;
}
async function loadProxyRules() {
  try {
    renderProxyRules(await pywebview.api.get_proxyings());
  } catch (e) {
    proxyList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function deleteProxyRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_proxying(id);
    await loadProxyRules();
  } catch (e) {
    alert("删除失败");
  }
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
  document.querySelector('input[name="rewrite-type"][value="0"]').checked = true;
}

function hideRewriteModal() {
  modalRewrite.classList.remove("show");
}
async function addProxyRule() {
  const n = inputName.value.trim(),
    d = inputDomains.value.trim(),
    m = parseInt(document.querySelector('input[name="mode"]:checked').value),
    s = inputSilent.checked;
  if (!d) {
    alert("请输入域名");
    return;
  }
  try {
    const newRule = await pywebview.api.add_proxying(
      n,
      d
        .split(",")
        .map((x) => x.trim())
        .filter((x) => x),
      m,
      s,
    );
    hideProxyModal();
    await loadProxyRules();
    scrollToAndHighlight(proxyList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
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
    const modifyCount = Array.isArray(action.modifies) ? action.modifies.length : 0;
    return `修改项: ${modifyCount} 条`;
  }

  return "未识别的重写方式";
}

function renderRewriteRules(r) {
  if (!r || r.length === 0) {
    rewriteList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    const method = r2.method || "全部方法";
    const wildcardText = r2.wildcard ? "通配" : "精准";
    const enabledText = r2.isEnabled ? "已启用" : "未启用";
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-meta">类型: ${escapeHtml(getRewriteTypeName(r2))} | 方法: ${escapeHtml(method)} | 匹配: ${wildcardText}</div><div class="rule-url">目标: ${escapeHtml(r2.url)}</div><div class="rule-redirect">${escapeHtml(getRewriteDetail(r2))}</div><div class="rule-tags"><span class="tag ${r2.isEnabled ? "tag-enabled" : "tag-disabled"}">${enabledText}</span></div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  rewriteList.innerHTML = h;
}
async function loadRewriteRules() {
  try {
    renderRewriteRules(await pywebview.api.get_rewrites());
  } catch (e) {
    rewriteList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addRewriteRule() {
  try {
    const rewriteType = parseInt(
      document.querySelector('input[name="rewrite-type"]:checked').value,
      10,
    );
    const newRule = await pywebview.api.add_rewrite(rewriteType);
    hideRewriteModal();
    await loadRewriteRules();
    scrollToAndHighlight(rewriteList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteRewriteRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_rewrite(id);
    await loadRewriteRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderScriptRules(r) {
  if (!r || r.length === 0) {
    scriptList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">路径: ${escapeHtml(r2.url)}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  scriptList.innerHTML = h;
}
async function loadScriptRules() {
  try {
    renderScriptRules(await pywebview.api.get_scripts());
  } catch (e) {
    scriptList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addScriptRule() {
  try {
    const newRule = await pywebview.api.add_script();
    await loadScriptRules();
    scrollToAndHighlight(scriptList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteScriptRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_script(id);
    await loadScriptRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderBreakpointRules(r) {
  if (!r || r.length === 0) {
    breakpointList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">URL: ${escapeHtml(r2.url)}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  breakpointList.innerHTML = h;
}
async function loadBreakpointRules() {
  try {
    renderBreakpointRules(await pywebview.api.get_breakpoints());
  } catch (e) {
    breakpointList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addBreakpointRule() {
  try {
    const newRule = await pywebview.api.add_breakpoint();
    await loadBreakpointRules();
    scrollToAndHighlight(breakpointList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteBreakpointRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_breakpoint(id);
    await loadBreakpointRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderGatewayRules(r) {
  if (!r || r.length === 0) {
    gatewayList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">URL: ${escapeHtml(r2.url)}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  gatewayList.innerHTML = h;
}
async function loadGatewayRules() {
  try {
    renderGatewayRules(await pywebview.api.get_gateways());
  } catch (e) {
    gatewayList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addGatewayRule() {
  try {
    const newRule = await pywebview.api.add_gateway();
    await loadGatewayRules();
    scrollToAndHighlight(gatewayList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteGatewayRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_gateway(id);
    await loadGatewayRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderMirrorRules(r) {
  if (!r || r.length === 0) {
    mirrorList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">模式: ${escapeHtml(r2.pattern)}</div><div class="rule-redirect">替换: ${escapeHtml(r2.replacement)}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  mirrorList.innerHTML = h;
}
async function loadMirrorRules() {
  try {
    renderMirrorRules(await pywebview.api.get_mirrors());
  } catch (e) {
    mirrorList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addMirrorRule() {
  try {
    const newRule = await pywebview.api.add_mirror();
    await loadMirrorRules();
    scrollToAndHighlight(mirrorList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteMirrorRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_mirror(id);
    await loadMirrorRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderSecondaryProxyRules(r) {
  if (!r || r.length === 0) {
    secondaryProxyList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">${escapeHtml(r2.host)}:${escapeHtml(r2.port)}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  secondaryProxyList.innerHTML = h;
}
async function loadSecondaryProxyRules() {
  try {
    renderSecondaryProxyRules(await pywebview.api.get_secondary_proxies());
  } catch (e) {
    secondaryProxyList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addSecondaryProxyRule() {
  try {
    const newRule = await pywebview.api.add_secondary_proxy();
    await loadSecondaryProxyRules();
    scrollToAndHighlight(secondaryProxyList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteSecondaryProxyRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_secondary_proxy(id);
    await loadSecondaryProxyRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderReverseProxyRules(r) {
  if (!r || r.length === 0) {
    reverseProxyList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">本地端口: ${escapeHtml(r2.localPort)}</div><div class="rule-redirect">代理: ${escapeHtml(r2.remoteHost)}:${escapeHtml(r2.remotePort)}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  reverseProxyList.innerHTML = h;
}
async function loadReverseProxyRules() {
  try {
    renderReverseProxyRules(await pywebview.api.get_reverse_proxies());
  } catch (e) {
    reverseProxyList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addReverseProxyRule() {
  try {
    const newRule = await pywebview.api.add_reverse_proxy();
    await loadReverseProxyRules();
    scrollToAndHighlight(reverseProxyList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteReverseProxyRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_reverse_proxy(id);
    await loadReverseProxyRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderReportServerRules(r) {
  if (!r || r.length === 0) {
    reportServerList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">目标: ${escapeHtml(r2.pattern)}</div><div class="rule-redirect">URL: ${escapeHtml(r2.url)}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  reportServerList.innerHTML = h;
}
async function loadReportServerRules() {
  try {
    renderReportServerRules(await pywebview.api.get_report_servers());
  } catch (e) {
    reportServerList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addReportServerRule() {
  try {
    const newRule = await pywebview.api.add_report_server();
    await loadReportServerRules();
    scrollToAndHighlight(reportServerList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteReportServerRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_report_server(id);
    await loadReportServerRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderNetworkConditionRules(r) {
  if (!r || r.length === 0) {
    networkConditionList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">端点: ${escapeHtml(r2.endpoint)}</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  networkConditionList.innerHTML = h;
}
async function loadNetworkConditionRules() {
  try {
    renderNetworkConditionRules(await pywebview.api.get_network_conditions());
  } catch (e) {
    networkConditionList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addNetworkConditionRule() {
  try {
    const newRule = await pywebview.api.add_network_condition();
    await loadNetworkConditionRules();
    scrollToAndHighlight(networkConditionList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteNetworkConditionRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_network_condition(id);
    await loadNetworkConditionRules();
  } catch (e) {
    alert("删除失败");
  }
}

function renderCaptureFilterRules(r) {
  if (!r || r.length === 0) {
    captureFilterList.innerHTML = '<p class="empty">暂无规则</p>';
    return;
  }
  let h = "";
  r.forEach((r2) => {
    h += `<div class="rule-item" data-id="${escapeHtml(r2.id)}"><div class="rule-info"><div class="rule-name">${escapeHtml(r2.name || "未命名")}</div><div class="rule-url">搜索条件: ${escapeHtml(r2.condition_count)} 条</div></div><div class="rule-actions"><button class="btn btn-danger btn-small" data-action="delete">删除</button></div></div>`;
  });
  captureFilterList.innerHTML = h;
}
async function loadCaptureFilterRules() {
  try {
    renderCaptureFilterRules(await pywebview.api.get_capture_filters());
  } catch (e) {
    captureFilterList.innerHTML = '<p class="empty">加载失败</p>';
  }
}
async function addCaptureFilterRule() {
  try {
    const newRule = await pywebview.api.add_capture_filter();
    await loadCaptureFilterRules();
    scrollToAndHighlight(captureFilterList, newRule.id);
  } catch (e) {
    alert("添加失败");
  }
}
async function deleteCaptureFilterRule(id) {
  if (!confirm("确定删除?")) return;
  try {
    await pywebview.api.delete_capture_filter(id);
    await loadCaptureFilterRules();
  } catch (e) {
    alert("删除失败");
  }
}

bindDeleteAction(proxyList, deleteProxyRule);
bindDeleteAction(rewriteList, deleteRewriteRule);
bindDeleteAction(scriptList, deleteScriptRule);
bindDeleteAction(breakpointList, deleteBreakpointRule);
bindDeleteAction(gatewayList, deleteGatewayRule);
bindDeleteAction(mirrorList, deleteMirrorRule);
bindDeleteAction(secondaryProxyList, deleteSecondaryProxyRule);
bindDeleteAction(reverseProxyList, deleteReverseProxyRule);
bindDeleteAction(reportServerList, deleteReportServerRule);
bindDeleteAction(networkConditionList, deleteNetworkConditionRule);
bindDeleteAction(captureFilterList, deleteCaptureFilterRule);

btnAddProxy.addEventListener("click", showProxyModal);
modalProxyClose.addEventListener("click", hideProxyModal);
btnProxyCancel.addEventListener("click", hideProxyModal);
btnProxyConfirm.addEventListener("click", addProxyRule);
btnAddRewrite.addEventListener("click", showRewriteModal);
modalRewriteClose.addEventListener("click", hideRewriteModal);
btnRewriteCancel.addEventListener("click", hideRewriteModal);
btnRewriteConfirm.addEventListener("click", addRewriteRule);
btnAddScript.addEventListener("click", addScriptRule);
btnAddBreakpoint.addEventListener("click", addBreakpointRule);
btnAddGateway.addEventListener("click", addGatewayRule);
btnAddMirror.addEventListener("click", addMirrorRule);
btnAddSecondaryProxy.addEventListener("click", addSecondaryProxyRule);
btnAddReverseProxy.addEventListener("click", addReverseProxyRule);
btnAddReportServer.addEventListener("click", addReportServerRule);
btnAddNetworkCondition.addEventListener("click", addNetworkConditionRule);
btnAddCaptureFilter.addEventListener("click", addCaptureFilterRule);
modalProxy.addEventListener("click", function (e) {
  if (e.target === modalProxy) hideProxyModal();
});
modalRewrite.addEventListener("click", function (e) {
  if (e.target === modalRewrite) hideRewriteModal();
});
document.addEventListener("DOMContentLoaded", function () {
  console.log("Reqable Config Tool 已启动");
});

async function checkConfigAndSetup(btnId, listId, configCheckFn, loadFn) {
  try {
    const exists = await configCheckFn();
    if (!exists) {
      const btn = document.getElementById(btnId);
      const list = document.getElementById(listId);
      const panel = list.closest(".panel");
      if (panel) {
        panel.setAttribute("data-collapsed", "false");
        const collapseBtn = panel.querySelector(".btn-collapse");
        if (collapseBtn) collapseBtn.title = "折叠";
      }
      btn.disabled = true;
      btn.title = "请先在 Reqable 中手动添加一次该配置";
      btn.classList.add("btn-disabled");
      list.innerHTML =
        '<p class="empty">配置文件不存在，请先在 Reqable 中手动添加一次该配置</p>';
      return false;
    }
    loadFn();
    return true;
  } catch (e) {
    loadFn();
    return true;
  }
}

window.addEventListener("pywebviewready", async function () {
  // 检测 Reqable 进程状态
  await checkConfigAndSetup(
    "btn-add-proxy",
    "proxy-list",
    pywebview.api.ssl_proxy_config_exists,
    loadProxyRules,
  );
  await checkConfigAndSetup(
    "btn-add-rewrite",
    "rewrite-list",
    pywebview.api.rewrite_config_exists,
    loadRewriteRules,
  );
  await checkConfigAndSetup(
    "btn-add-script",
    "script-list",
    pywebview.api.script_config_exists,
    loadScriptRules,
  );
  await checkConfigAndSetup(
    "btn-add-breakpoint",
    "breakpoint-list",
    pywebview.api.breakpoint_config_exists,
    loadBreakpointRules,
  );
  await checkConfigAndSetup(
    "btn-add-gateway",
    "gateway-list",
    pywebview.api.gateway_config_exists,
    loadGatewayRules,
  );
  await checkConfigAndSetup(
    "btn-add-mirror",
    "mirror-list",
    pywebview.api.mirror_config_exists,
    loadMirrorRules,
  );
  await checkConfigAndSetup(
    "btn-add-secondary-proxy",
    "secondary-proxy-list",
    pywebview.api.secondary_proxy_config_exists,
    loadSecondaryProxyRules,
  );
  await checkConfigAndSetup(
    "btn-add-reverse-proxy",
    "reverse-proxy-list",
    pywebview.api.reverse_proxy_config_exists,
    loadReverseProxyRules,
  );
  await checkConfigAndSetup(
    "btn-add-report-server",
    "report-server-list",
    pywebview.api.report_server_config_exists,
    loadReportServerRules,
  );
  await checkConfigAndSetup(
    "btn-add-network-condition",
    "network-condition-list",
    pywebview.api.network_condition_config_exists,
    loadNetworkConditionRules,
  );
  await checkConfigAndSetup(
    "btn-add-capture-filter",
    "capture-filter-list",
    pywebview.api.capture_filter_config_exists,
    loadCaptureFilterRules,
  );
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
      loadProxyRules(),
      loadRewriteRules(),
      loadScriptRules(),
      loadBreakpointRules(),
      loadGatewayRules(),
      loadMirrorRules(),
      loadSecondaryProxyRules(),
      loadReverseProxyRules(),
      loadReportServerRules(),
      loadNetworkConditionRules(),
      loadCaptureFilterRules(),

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
