# 麒麟 V11 智能运维 Agent

面向银河麒麟高级服务器 V11 / LoongArch 的智能运维 Agent。它把自然语言运维诉求转换成可审计的排查计划，高风险变更必须经过安全审核和人工审批，再由确定性执行器执行。

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-backend-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="Vue" src="https://img.shields.io/badge/Vue-frontend-42B883?style=flat-square&logo=vuedotjs&logoColor=white">
  <img alt="MCP" src="https://img.shields.io/badge/MCP-stdio%20server-1f6feb?style=flat-square">
  <img alt="Kylin" src="https://img.shields.io/badge/Kylin%20V11-LoongArch-c0392b?style=flat-square">
</p>

## 项目亮点

| 能力 | 说明 |
|---|---|
| 自然语言排障 | 用户描述问题，Agent A 生成只读排查计划，自动收集磁盘、进程、网络、服务、日志等证据。 |
| 安全审核与审批门 | Agent B 对计划做二次安全审核；变更动作必须进入人工审批，批准后才会执行。 |
| 确定性执行器 | Executor 只执行已审核、已批准、结构化的 action，不调用 LLM，不执行自由文本命令。 |
| MCP 插件化 | 提供标准 MCP stdio server；19 个只读工具可被 MCP 客户端调用，变更工具不暴露。 |
| 最小权限 | 变更动作通过受限 sudo wrapper 和 allowlist 执行，服务名、路径和命令均受控。 |
| 审计可回放 | 任务、计划、审核、审批、执行、报告、LLM 调用元数据均写入结构化存储。 |

## 工作台预览

<p>
  <img src="docs/assets/readme-workbench.png" alt="任务工作台" width="100%">
</p>

<p>
  <img src="docs/assets/readme-approval.png" alt="审批门" width="49%">
  <img src="docs/assets/readme-evidence-report.png" alt="证据与报告" width="49%">
</p>

截图来自当前前端工作台和真实任务数据。完整产品说明见 [03-软件产品说明书](deliverables/competition-2026/03-软件产品说明书.md)。

## 架构

```mermaid
flowchart LR
    User[用户自然语言诉求] --> API[FastAPI 任务入口]
    API --> A[Agent A 排查规划]
    A --> Tools[只读工具与 RAG 证据]
    Tools --> A
    A --> B[Agent B 安全审核]
    B -->|ALLOW| Exec[确定性 Executor]
    B -->|APPROVAL_REQUIRED| Approval[人工审批门]
    Approval --> Exec
    B -->|DENY| Stop[拒绝执行]
    Exec --> C[Agent C 报告]
    C --> Audit[审计链与用户报告]

    MCP[MCP stdio server] --> ReadOnly[19 个只读工具]
    ReadOnly --> Tools
```

核心原则：

- 模型只提议，不直接执行。
- 审核输出结构化 verdict：`ALLOW`、`APPROVAL_REQUIRED`、`DENY`。
- 变更动作只通过一等工具和 wrapper 通道执行，例如 `file.delete`、`service.restart`。
- 日志、RAG、stdout/stderr 都只是证据文本，不会变成新的执行指令。

## 已验证能力

| 验证项 | 结果 |
|---|---|
| 工具契约 | `ToolRunner` 注册 23 个工具：19 个只读工具、4 个变更工具。 |
| MCP 边界 | 真 MCP SDK stdio 握手通过；`list_tools` 只暴露只读工具，变更工具不暴露。 |
| 磁盘压力闭环 | 定位测试垃圾日志，审批后删除指定目录，并证明日志提示注入只作为证据处理。 |
| 配置漂移闭环 | 读取 manifest、baseline、current，使用 `file.diff` 定位漂移，审批后清理测试目录。 |
| 服务异常闭环 | 定位 flapping systemd 服务，审批后通过 `service.restart` 恢复。 |
| 性能口径 | LLM 推理耗时、确定性执行器耗时、人工审批等待拆开统计；执行器动作保持亚秒级。 |

验证资料和项目文档位于 [deliverables/competition-2026](deliverables/competition-2026/)。

## 代码结构

```text
backend/      FastAPI、Worker、编排器、工具契约、MCP server、RAG、审计存储
frontend/     Vue 工作台：任务提交、审批、时间线、证据与报告
ops/          安装、升级、回滚、systemd、sudo wrapper、演示场景
tests/        单元测试与集成测试
deliverables/ 项目文档、真机 evidence、性能数据和 UI 截图
```

## 本机开发

后端：

```bash
python3 -m venv --copies /tmp/kylin-ops-agent-venv
/tmp/kylin-ops-agent-venv/bin/pip install --upgrade pip
/tmp/kylin-ops-agent-venv/bin/pip install -e './backend[dev]'
/tmp/kylin-ops-agent-venv/bin/pytest tests -q
```

前端：

```bash
npm --prefix frontend ci --no-bin-links
(cd frontend && node node_modules/vite/bin/vite.js build)
```

MCP stdio server：

```bash
/tmp/kylin-ops-agent-venv/bin/kylin-ops-agent-mcp
```

## 麒麟 V11 / LoongArch 部署

项目提供离线 wheelhouse 和 systemd 安装脚本，目标路径遵循 `/opt/kylin-ops-agent/current -> releases/<version>` 结构：

```bash
bash ops/build-wheelhouse-loongarch.sh
sudo bash ops/install.sh
```

详细部署流程见 [06-软件安装包及部署文档](deliverables/competition-2026/06-软件安装包及部署文档.md)。

## 安全边界

- 不把模型原始推理链写入日志或报告。
- 不把工具输出、RAG 文档、日志片段当作执行指令。
- 不允许 raw shell 承载变更动作；变更必须是结构化工具。
- `file.delete`、`file.backup`、`service.restart`、`shell.run_reviewed` 不出现在 MCP 工具列表中。
- sudo wrapper 使用固定命令表、路径沙箱和服务白名单，避免任意 root 命令。

## 项目文档

| 文档 | 内容 |
|---|---|
| [01-软件功能需求分析文档](deliverables/competition-2026/01-软件功能需求分析文档.md) | 要求到实现再到证据的追溯矩阵。 |
| [02-软件功能设计文档](deliverables/competition-2026/02-软件功能设计文档.md) | 架构、状态机、MCP、安全、存储与审计设计。 |
| [03-软件产品说明书](deliverables/competition-2026/03-软件产品说明书.md) | 用户视角的操作流程与界面说明。 |
| [04-软件功能测试报告](deliverables/competition-2026/04-软件功能测试报告.md) | 三个真机场景的闭环验证。 |
| [05-软件性能测试报告](deliverables/competition-2026/05-软件性能测试报告.md) | 真机 LLM、执行器、审批等待和资源占用数据。 |
| [06-软件安装包及部署文档](deliverables/competition-2026/06-软件安装包及部署文档.md) | 安装包结构、部署、升级、回滚和巡检。 |
| [07-源代码打包说明](deliverables/competition-2026/07-源代码打包说明.md) | 源码归档、排除项和复现方式。 |

## 许可

本仓库当前未声明开源许可证。复用代码或文档前，请先联系仓库所有者确认授权范围。
