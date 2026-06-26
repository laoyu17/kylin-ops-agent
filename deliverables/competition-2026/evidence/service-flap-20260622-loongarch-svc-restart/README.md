# service-flap 真机闭环证据

- 主机：`win000k10091`
- 架构：`loongarch64`
- release：`/opt/kylin-ops-agent/releases/20260622140842-svc-restart`
- 任务：`task_3e145d239503`
- 审批单：`approval_req_c901355a6aa0`
- 最终状态：`COMPLETED`

## 关键验收点

- 场景注入后，`kylin-agent-demo-flap.service` 为 `failed`。
- 审批单只包含一个变更动作：`service.restart`。
- 目标服务为 `kylin-agent-demo-flap.service`。
- `expected_effect = mutating`，`requires_sudo = true`。
- 批准后目标服务恢复为 `active`。
- 场景清理后失败服务列表为空。
- 新 release 上真实 MCP stdio `list_tools` 返回 19 个只读工具，`service.restart` 未暴露。

## 文件说明

- `setup.log`：场景创建日志。
- `pre-service-status.txt`：修复前服务失败状态。
- `preapproval.json` / `preapproval-summary.json`：审批前任务与审批摘要。
- `approval_response.json`：审批响应。
- `final.json`：最终任务详情。
- `events.json`：任务事件流。
- `post-is-active.txt` / `post-service-status.txt`：审批执行后的服务状态。
- `mcp-list-tools-after-service-restart.json`：MCP 工具暴露边界复核。
- `cleanup-check.txt`：清理后失败服务核验。
