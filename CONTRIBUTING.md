# 贡献指南

感谢你对 PM Demo Studio 感兴趣！

## 开发环境

- 仅需 Python ≥ 3.9，**零第三方依赖**，无需安装任何包。
- 启动：`python3 app.py` → http://localhost:8765（换端口：`PORT=9000 python3 app.py`）
- 端到端自测：服务启动后运行 `python3 smoke_test.py`，输出 `ALL PASS` 即通过。

## 代码结构

| 文件 | 职责 |
| --- | --- |
| `app.py` | HTTP 服务、API 路由、本地 JSON 存储、可选 LLM 调用 |
| `engine.py` | PM 知识引擎：访谈问题库、完备度评分、需求合成、PRD 生成 |
| `demo.py` | 规则模板 Demo 生成器（Web / 移动端单文件 HTML） |
| `static/` | 前端 SPA（原生 JS，无框架） |
| `seed/` | 内置示例项目（首次启动自动导入） |

## 约定

- 保持**零第三方依赖**：后端只用 Python 标准库，前端不引入框架/CDN。
- 生成的 demo 必须是**单文件、离线可打开**的 HTML，不引用外部资源。
- 访谈问题库改动请同步考虑完备度权重与追问触发词。
- 用户数据一律落在 `data/`（已 gitignore），**严禁把真实客户信息或 API Key 写进代码、示例或测试**。
- 提交信息建议遵循 Conventional Commits（`feat:` / `fix:` / `docs:` …）。

## 提交流程

1. Fork → 新建分支 → 修改。
2. 运行 `python3 smoke_test.py` 确认通过；涉及 demo 生成的改动请人工打开生成的 HTML 点一遍核心流程。
3. 提 PR，说明动机、改动点与验证方式。

## 好的贡献方向

- 更多行业假数据包 / 页面模板（`demo.py`）
- 访谈问题库与追问规则打磨（`engine.py`）
- 更多 LLM 提供商的默认配置与提示词优化
- 界面截图、使用教程、翻译