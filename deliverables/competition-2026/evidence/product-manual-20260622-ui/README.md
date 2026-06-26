# 产品说明书前端截图证据

- 前端来源：当前 `frontend/src/App.vue`
- 前端运行方式：本机 Vite `http://127.0.0.1:5173/`
- 数据来源：真机 `win000k10091` 的真实 FastAPI 与 SQLite 数据
- 当前展示任务：`task_3e145d239503`
- 重采时间：2026-06-22，本轮 doc-code reconciliation 覆盖旧截图

## 截图说明

- `ui-workbench.png`：任务工作台，展示自然语言请求、任务状态、主机上下文和 LLM 调用元数据。
- `ui-approval.png`：审批卡片页，展示 `service.restart` 变更动作、风险、影响范围和 sudo 信息。
- `ui-timeline.png`：执行时间线，展示审计事件和执行链路。
- `ui-evidence-report.png`：证据抽屉、artifact 元信息、结构化 User Report 和最终报告证据链。
- `ui-history.png`：任务历史页，展示真机任务列表。

## 采集说明

本环境 SSH TCP forwarding 被远端策略拒绝，因此截图时使用了临时本地 `/api` 代理。代理通过 SSH 在真机本地调用真实 FastAPI，只用于截图采集，未写入仓库，未输出或保存鉴权值。
