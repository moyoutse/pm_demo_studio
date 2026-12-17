/* PM Demo Studio 前端逻辑 */
const $ = (id) => document.getElementById(id);
const api = async (path, method = "GET", body) => {
  const opt = { method, headers: { "Content-Type": "application/json" } };
  if (body !== undefined) opt.body = JSON.stringify(body);
  const r = await fetch(path, opt);
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || ("请求失败 " + r.status));
  return data;
};
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const toast = (msg) => { const t = $("toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("show"), 2600); };

const App = {
  bank: [], llm: false, projects: [], pid: null, proj: null, comp: null, followups: [],
  editing: false, dirtyAnswers: {},

  async init() {
    const b = await api("/api/bank");
    this.bank = b.dims; this.llm = b.llm;
    $("llmBadge").textContent = this.llm ? "🟣 大模型增强模式" : "⚪ 规则模板模式（可在设置中接入模型）";
    await this.loadProjects();
    this.loadSettings();
  },

  async loadProjects(keep) {
    const d = await api("/api/projects");
    this.projects = d.projects;
    const sel = $("projSelect");
    sel.innerHTML = this.projects.map(p => `<option value="${p.id}">${esc(p.name)}（${p.score}%）</option>`).join("");
    if (!this.projects.length) {
      this.pid = null; this.proj = null;
      sel.innerHTML = '<option>暂无项目</option>';
      this.newProject();
      return;
    }
    const pid = keep && this.projects.some(p => p.id === keep) ? keep : (this.pid && this.projects.some(p => p.id === this.pid) ? this.pid : this.projects[0].id);
    await this.switchProject(pid);
  },

  async switchProject(pid) {
    if (!pid) return;
    this.pid = pid; $("projSelect").value = pid;
    const d = await api("/api/projects/" + pid);
    this.proj = d.project; this.comp = d.completeness; this.followups = d.followups;
    this.dirtyAnswers = {};
    this.renderAll();
  },

  renderAll() {
    const p = this.proj;
    $("projMeta").textContent = p ? `${p.client || "未填客户"} · ${p.platform === "mobile" ? "移动端" : "Web 端"} · 创建于 ${p.created_at}` : "—";
    this.renderDash(); this.renderQuestions(); this.renderFeatures(); this.renderPrd();
    this.renderDemo(); this.renderLoop();
  },

  tab(name) {
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("on"));
    $("tab-" + name).classList.add("on");
    document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("on", a.dataset.tab === name));
  },

  /* ---------- 访谈 ---------- */
  renderDash() {
    const c = this.comp; if (!c) return;
    const color = c.score >= 75 ? "#059669" : c.score >= 50 ? "#f59e0b" : "#ef4444";
    const dims = c.dims.map(d => {
      const cls = d.required_missing > 0 ? "bad" : d.percent < 60 ? "warn" : "";
      return `<div class="dim ${cls}"><div class="n"><span>${d.name}</span><span>${d.answered}/${d.total}</span></div><div class="bar"><i style="width:${d.percent}%"></i></div></div>`;
    }).join("");
    const missing = c.missing_required.length
      ? `<div class="missing"><b>还缺 ${c.missing_required.length} 个必答项：</b>${c.missing_required.map(m => esc(m.text)).join("； ")}</div>` : "";
    $("dash").innerHTML = `<div class="top-row">
      <div class="score-ring" style="background:${color}">${c.score}%</div>
      <div class="advice"><b>信息完备度：${c.level}</b><br>${c.advice}${c.gate_ok ? "" : '<br><span style="color:#b91c1c">⛔ 未过生成闸门：必须先回答「目标用户」和「期望能力」。</span>'}</div></div>
      <div class="dim-bars">${dims}</div>${missing}`;
  },

  renderQuestions() {
    const p = this.proj; if (!p) return;
    const fuByDim = {};
    this.followups.forEach(f => { (fuByDim[f.dim] = fuByDim[f.dim] || []).push(f); });
    let html = "";
    for (const d of this.bank) {
      html += `<div class="dim-block"><div class="dim-title">${d.name}<span class="w">权重 ${d.weight}%</span></div>`;
      for (const q of d.questions) {
        const a = p.answers[q.id] || {};
        const val = this.dirtyAnswers[q.id] !== undefined ? this.dirtyAnswers[q.id] : (a.text || "");
        const stat = a.text ? (a.status === "draft"
          ? `<span class="tag draft">草稿·待确认</span><span class="linklike" onclick="App.confirmAnswer('${q.id}')">✓ 确认无误</span>`
          : `<span class="tag ok">已确认</span>`) : "";
        html += `<div class="q"><div class="qt">${q.required ? '<span class="req">必答</span>' : ""}<span>${esc(q.text)}</span></div>
          <div class="qh">💡 ${esc(q.hint || "")}</div>
          <textarea id="ans-${q.id}" oninput="App.dirtyAnswers['${q.id}']=this.value" onblur="App.saveAnswer('${q.id}')" placeholder="记录访谈得到的回答……">${esc(val)}</textarea>
          <div class="stat">${stat}</div></div>`;
        for (const f of (fuByDim[d.id] || []).filter(f => f.parent === q.id)) {
          const fa = p.answers[f.id] || {};
          const fval = this.dirtyAnswers[f.id] !== undefined ? this.dirtyAnswers[f.id] : (fa.text || "");
          html += `<div class="q followup"><div class="qt"><span class="tag fu">追问</span><span>${esc(f.text)}</span></div>
            <textarea id="ans-${f.id}" oninput="App.dirtyAnswers['${f.id}']=this.value" onblur="App.saveAnswer('${f.id}')" placeholder="追问得到的补充信息……">${esc(fval)}</textarea></div>`;
        }
      }
      html += "</div>";
    }
    $("questionArea").innerHTML = html;
  },

  async saveAnswer(qid) {
    const text = this.dirtyAnswers[qid];
    if (text === undefined) return;
    const p = this.proj;
    const prev = p.answers[qid] || {};
    if ((prev.text || "") === text) { delete this.dirtyAnswers[qid]; return; }
    p.answers[qid] = { text, status: text ? "confirmed" : "" };
    delete this.dirtyAnswers[qid];
    try {
      const d = await api("/api/projects/" + this.pid, "PUT", { answers: p.answers });
      this.proj = d.project; this.comp = d.completeness; this.followups = d.followups;
      this.renderDash();
      // 追问出现/消失需要重绘问题区，但避免打断正在输入：仅当追问集合变化时重绘
      this.renderQuestionsSoft();
    } catch (e) { toast(e.message); }
  },

  renderQuestionsSoft() {
    const active = document.activeElement;
    if (active && active.tagName === "TEXTAREA") {
      // 只更新仪表盘，追问区在下次切换/刷新时更新，避免打断输入
      const cur = this.followups.map(f => f.id).join(",");
      if (cur !== this._lastFu) { this._lastFu = cur; }
      return;
    }
    this._lastFu = this.followups.map(f => f.id).join(",");
    this.renderQuestions();
  },

  async confirmAnswer(qid) {
    const p = this.proj;
    if (p.answers[qid]) p.answers[qid].status = "confirmed";
    const d = await api("/api/projects/" + this.pid, "PUT", { answers: p.answers });
    this.proj = d.project; this.comp = d.completeness; this.followups = d.followups;
    this.renderDash(); this.renderQuestions();
    toast("已确认");
  },

  toggleImport() { $("importBox").classList.toggle("hide"); },

  async extract() {
    const text = $("transcript").value.trim();
    if (text.length < 20) return toast("请先粘贴至少 20 字的纪要内容");
    $("extractResult").textContent = "抽取中……";
    try {
      const d = await api(`/api/projects/${this.pid}/extract`, "POST", { transcript: text });
      this.proj = d.project; this.comp = d.completeness; this.followups = d.followups;
      this.renderAll();
      $("extractResult").textContent = `✅ 已用${d.mode === "llm" ? "大模型" : "关键词规则"}抽取 ${d.added} 条草稿答案（黄色标记），请逐条核对并点「确认无误」。`;
      toast(`抽取完成：新增 ${d.added} 条草稿`);
    } catch (e) { $("extractResult").textContent = ""; toast(e.message); }
  },

  /* ---------- PRD ---------- */
  async synthesize() {
    try {
      const d = await api(`/api/projects/${this.pid}/synthesize`, "POST");
      this.proj = d.project; this.comp = d.completeness;
      this.renderAll();
      toast("已合成需求并生成 PRD");
    } catch (e) { toast(e.message); }
  },

  renderFeatures() {
    const fs = this.proj?.features || [];
    if (!fs.length) { $("featureBody").innerHTML = '<tr><td colspan="5" class="empty">先在访谈中回答「期望能力」，再点击右上角「合成需求」</td></tr>'; return; }
    const typeOpts = [["dashboard", "看板/统计"], ["list", "列表/管理"], ["form", "表单/流程"], ["detail", "详情/档案"]];
    const prioOpts = [["must", "Must 必须"], ["should", "Should 应该"], ["could", "Could 可以"], ["wont", "Won't 暂不"]];
    $("featureBody").innerHTML = fs.map((f, i) => `<tr>
      <td>${f.id}</td><td><b>${esc(f.name)}</b></td>
      <td><select onchange="App.editFeature(${i},'type',this.value)">${typeOpts.map(([v, t]) => `<option value="${v}" ${f.type === v ? "selected" : ""}>${t}</option>`).join("")}</select></td>
      <td><select onchange="App.editFeature(${i},'priority',this.value)">${prioOpts.map(([v, t]) => `<option value="${v}" ${f.priority === v ? "selected" : ""}>${t}</option>`).join("")}</select></td>
      <td class="story">${esc(f.story)}</td></tr>`).join("");
  },

  async editFeature(i, key, val) {
    this.proj.features[i][key] = val;
    try {
      const d = await api("/api/projects/" + this.pid, "PUT", { features: this.proj.features });
      this.proj = d.project;
      toast("已保存，点「刷新 PRD」同步到文档");
    } catch (e) { toast(e.message); }
  },

  renderPrd() {
    $("prdView").textContent = this.proj?.prd_md || "尚未生成";
    const hints = [
      "「这是需求还是解决方案？」客户说要一匹更快的马时，先还原他真正要解决的问题（更快到达）。",
      "INVEST：每条故事应独立、可协商、有价值、可估算、够小、可测试。",
      "MVP 裁剪：Must 超过 3 条时警惕——demo 阶段应聚焦 1-2 条核心流程走通。",
      "边界清单：空态 / 错误态 / 权限 / 极端数据 / 并发冲突 / 流程回退，PRD 第 6 节逐项打勾。",
      "demo 高光页面对准「决策人最想被验证的点」，而不是功能最多的页面。",
    ];
    $("pmHints").innerHTML = hints.map(h => `<div class="pmhint">📌 ${h}</div>`).join("");
  },

  downloadPrd() {
    if (!this.proj?.prd_md) return toast("请先生成 PRD");
    window.open(`/api/projects/${this.pid}/prd.md`);
  },

  /* ---------- Demo ---------- */
  renderDemo() {
    const c = this.comp, p = this.proj;
    if (!c) return;
    $("demoGate").innerHTML = c.gate_ok
      ? `<span class="gate-ok">✅ 已过生成闸门</span>　完备度 ${c.score}%（${c.level}）。${c.score < 75 ? "建议补齐必答项后再生成，demo 更贴需求。" : "信息充分，可以生成。"}　当前引擎：${this.llm ? "大模型（失败自动回退模板）" : "规则模板"}`
      : `<span class="gate-bad">⛔ 未过生成闸门</span>　必须先在访谈中回答「目标用户 u1」和「期望能力 c1」。这是防止 demo 跑偏的硬约束。`;
    const vs = p?.versions || [];
    if (vs.length) {
      const v = vs[vs.length - 1];
      $("demoVerInfo").textContent = `当前 v${v.n} · ${v.mode === "llm" ? "大模型生成" : "规则模板"} · ${v.created_at}`;
      $("demoFrame").src = `/preview/${this.pid}/${v.n}?t=${Date.now()}`;
    } else {
      $("demoVerInfo").textContent = "尚未生成 demo";
      $("demoFrame").src = "about:blank";
    }
  },

  async generate(note) {
    const btns = document.querySelectorAll("#tab-demo .btn.pri");
    btns.forEach(b => b.disabled = true);
    toast("生成中……大模型模式可能需要 1-2 分钟");
    try {
      const d = await api(`/api/projects/${this.pid}/generate`, "POST", { note: note || $("genNote").value.trim() });
      this.proj = d.project;
      this.renderDemo(); this.renderLoop();
      await this.loadProjects(this.pid);
      toast(`✅ Demo v${d.version} 已生成`);
      $("genNote").value = "";
      this.tab("demo");
    } catch (e) { toast(e.message); }
    btns.forEach(b => b.disabled = false);
  },

  latestVer() { const vs = this.proj?.versions || []; return vs.length ? vs[vs.length - 1].n : null; },
  openPreview() { const n = this.latestVer(); if (!n) return toast("请先生成 demo"); window.open(`/preview/${this.pid}/${n}`); },
  downloadDemo() { const n = this.latestVer(); if (!n) return toast("请先生成 demo"); window.open(`/preview/${this.pid}/${n}?download=1`); },

  /* ---------- 反馈闭环 ---------- */
  renderLoop() {
    const p = this.proj; if (!p) return;
    $("fbList").innerHTML = (p.feedback || []).map(f => `<div class="fb ${f.done ? "done" : ""}">
      <span class="t">${f.created_at}</span><span class="tx">${esc(f.text)}</span>
      <span class="linklike" style="margin-left:auto;flex:none" onclick="App.toggleFb('${f.id}')">${f.done ? "恢复" : "标记已处理"}</span></div>`).join("")
      || '<p class="empty">暂无反馈。把需求方看完 demo 的意见记在这里。</p>';
    $("verList").innerHTML = (p.versions || []).slice().reverse().map(v => `<div class="ver">
      <div class="vn">v${v.n}</div>
      <div><div><span class="mode-tag ${v.mode}">${v.mode === "llm" ? "大模型" : "规则模板"}</span> ${esc(v.iteration || "首版")}</div>
      <div class="meta">${v.created_at} · 完备度 ${v.score}% · ${esc(v.note || "")}</div></div>
      <div class="acts"><button class="btn small" onclick="window.open('/preview/${p.id}/${v.n}')">打开</button>
      <button class="btn small" onclick="window.open('/preview/${p.id}/${v.n}?download=1')">下载</button></div></div>`).join("")
      || '<p class="empty">暂无版本</p>';
  },

  async addFeedback() {
    const text = $("fbText").value.trim();
    if (!text) return toast("请先填写反馈内容");
    const d = await api(`/api/projects/${this.pid}/feedback`, "POST", { text });
    this.proj = d.project; $("fbText").value = "";
    this.renderLoop(); toast("已记录");
  },

  async toggleFb(id) {
    const f = this.proj.feedback.find(x => x.id === id);
    f.done = !f.done;
    const d = await api("/api/projects/" + this.pid, "PUT", { feedback: this.proj.feedback });
    this.proj = d.project; this.renderLoop();
  },

  async iterate() {
    const pending = (this.proj?.feedback || []).filter(f => !f.done).map(f => "· " + f.text).join("\n");
    if (!pending) return toast("没有未处理的反馈；如需直接重生成请到「Demo 生成」页");
    if (!this.latestVer()) return toast("请先生成首版 demo");
    await this.generate("根据需求方反馈迭代：\n" + pending);
  },

  /* ---------- 项目 ---------- */
  newProject() {
    this.editing = false;
    $("pmTitle").textContent = "新建项目";
    $("pmName").value = ""; $("pmClient").value = ""; $("pmPlatform").value = "web";
    $("pmDelete").classList.add("hide");
    $("projModal").classList.remove("hide");
  },

  editProject() {
    if (!this.proj) return;
    this.editing = true;
    $("pmTitle").textContent = "项目设置";
    $("pmName").value = this.proj.name; $("pmClient").value = this.proj.client || "";
    $("pmPlatform").value = this.proj.platform || "web";
    $("pmDelete").classList.remove("hide");
    $("projModal").classList.remove("hide");
  },

  closeModal() { $("projModal").classList.add("hide"); },

  async saveProject() {
    const body = { name: $("pmName").value.trim() || "未命名项目", client: $("pmClient").value.trim(), platform: $("pmPlatform").value };
    try {
      if (this.editing) {
        const d = await api("/api/projects/" + this.pid, "PUT", body);
        this.proj = d.project; this.comp = d.completeness; this.followups = d.followups;
        this.renderAll();
      } else {
        const d = await api("/api/projects", "POST", body);
        this.pid = d.project.id;
      }
      this.closeModal();
      await this.loadProjects(this.pid);
      toast("已保存");
    } catch (e) { toast(e.message); }
  },

  async deleteProject() {
    if (!confirm(`确认删除项目「${this.proj.name}」？访谈与版本记录将一并删除。`)) return;
    await api("/api/projects/" + this.pid, "DELETE");
    this.pid = null; this.closeModal();
    await this.loadProjects();
    toast("已删除");
  },

  /* ---------- 设置 ---------- */
  async loadSettings() {
    const s = await api("/api/settings");
    $("setEnabled").checked = !!s.enabled;
    $("setBase").value = s.base_url || "";
    $("setModel").value = s.model || "";
    $("setKey").placeholder = s.api_key_masked ? `留空不修改；当前：${s.api_key_masked}` : "尚未设置";
  },

  async saveSettings() {
    const body = { enabled: $("setEnabled").checked, base_url: $("setBase").value.trim(), model: $("setModel").value.trim() };
    if ($("setKey").value.trim()) body.api_key = $("setKey").value.trim();
    await api("/api/settings", "PUT", body);
    $("setKey").value = "";
    const b = await api("/api/bank"); this.llm = b.llm;
    $("llmBadge").textContent = this.llm ? "🟣 大模型增强模式" : "⚪ 规则模板模式（可在设置中接入模型）";
    this.renderDemo(); this.loadSettings();
    $("setMsg").textContent = "✅ 已保存。" + (this.llm ? "大模型增强已生效。" : "当前仍为规则模板模式。");
    toast("设置已保存");
  },

  async testLLM() {
    await this.saveSettings();
    $("setMsg").textContent = "测试中……";
    const d = await api("/api/settings/test", "POST", {});
    $("setMsg").textContent = d.ok ? `✅ 连接成功，模型回复：${d.reply}` : `❌ 连接失败：${d.error}`;
  },
};

App.init().catch(e => toast("初始化失败：" + e.message));