# 🧭 PM Demo Studio

**需求到 Demo 的全流程工作站** —— 给产品经理 / FDE 自己用的本地工具：结构化访谈 → 需求合成（PRD）→ 可点击 Demo → 反馈迭代，四步闭环。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-%E2%89%A53.9-3776ab)
![Dependencies](https://img.shields.io/badge/dependencies-0-success)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)

> **English**: A local, zero-dependency workstation for product managers / forward-deployed engineers. It turns structured customer interviews into a PRD (user stories + MoSCoW), then generates a **single-file clickable HTML prototype** (web admin or mobile app shell) you can send straight to stakeholders. Built-in PM question bank, completeness scoring with a generation gate, conditional follow-up questions, feedback-driven iteration and version history. Works fully offline with a rule/template engine; optionally plug in any OpenAI-compatible LLM API for higher-quality extraction and demo generation. All data stays on your machine. Run `python3 app.py` and open http://localhost:8765.

## ✨ 特性

- **结构化访谈引擎**：8 维度 24 题内置问题库（背景 / 角色 / 场景痛点 / 期望能力 / 数据规则 / 成功标准 / 约束 / 形态），每题带 PM 方法论提示；回答中出现「报表 / 审批 / 对接 / excel」等关键词自动弹出**条件追问**。
- **完备度闸门**：按维度加权打分，「目标用户 + 期望能力」未回答时禁止生成 demo，防止跑偏。
- **纪要抽取**：粘贴访谈纪要自动抽取答案草稿，逐条确认（接 LLM 后为语义级抽取）。
- **需求合成**：期望能力 → 功能清单 → 用户故事 + MoSCoW 优先级（可编辑）→ PRD（含边界异常清单、INVEST 自检），Markdown 导出。
- **可点击 Demo**：单文件 HTML 原型，Web 管理后台 / 移动端手机外壳两种形态；列表→详情、新建→提交→返回核心流程可点通；医疗 / 教育 / 电商 / 物流 / 金融 / 制造 6 个行业假数据包。**下载单文件直接发需求方，浏览器打开即用，无需部署。**
- **反馈闭环**：记录需求方反馈 → 带反馈重新生成 → 版本历史逐版对比。
- **隐私优先**：只监听 127.0.0.1，数据全部本地存储，零遥测。

## 🚀 快速开始

环境要求：Python ≥ 3.9（无需安装任何第三方包）。

```bash
git clone https://github.com/<your-name>/pm-demo-studio.git
cd pm-demo-studio
python3 app.py
```

浏览器打开 **http://localhost:8765**。macOS 用户也可以双击 `启动.command`。换端口：`PORT=9000 python3 app.py`。

首次启动会自动导入「示例：连锁口腔诊所客户管理」项目（访谈、PRD、Web/移动端 Demo 齐全），建议先把四个页面各点一遍再建自己的项目。

## 📖 工作流

1. **① 结构化访谈**：逐题记录访谈答案，盯住完备度仪表盘；或直接粘贴纪要抽取草稿再确认。
2. **② 需求与 PRD**：点「合成需求」拆解功能、生成用户故事与优先级；手动调整后刷新 PRD。
3. **③ Demo 生成**：过闸门后一键生成；「下载单文件」发给需求方。
4. **④ 反馈与版本**：记录意见 →「带未处理反馈重新生成」→ 版本对比。

## 🤖 可选：接入大模型（推荐）

在「⚙ 模型设置」填入任意 **OpenAI 兼容接口**（火山方舟/豆包、DeepSeek、OpenAI、本地 Ollama 等）的 Base URL、API Key、模型名并启用：

- 纪要抽取从关键词匹配升级为语义理解；
- Demo 由大模型按 PRD 定制生成，**失败自动回退规则模板，永远有产出**。

Key 只存在本机 `data/settings.json`（已 gitignore），除你填写的模型接口外不发送任何数据。详见 [SECURITY.md](SECURITY.md)。

## 📁 目录结构

```
app.py            本地服务 + API（纯标准库）
engine.py         PM 知识引擎：问题库 / 完备度 / 需求合成 / PRD
demo.py           规则模板 Demo 生成器（Web + 移动端）
static/           前端界面（原生 JS，无框架）
seed/             内置示例项目（首次启动自动导入）
data/             你的全部数据（gitignore；备份/迁移拷贝此目录即可）
smoke_test.py     端到端自测：服务启动后 python3 smoke_test.py
```

## 🗺 Roadmap

- [ ] Demo 视觉项目级定制（配色 / Logo / 参考风格）
- [ ] 更多行业假数据包与页面模板
- [ ] 访谈问题库自定义与导入导出
- [ ] README 界面截图与英文完整版

## 🤝 贡献

欢迎 PR！请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)（零依赖约定、自测要求、数据红线）。变更记录见 [CHANGELOG.md](CHANGELOG.md)。

## 📄 License

[MIT](LICENSE)