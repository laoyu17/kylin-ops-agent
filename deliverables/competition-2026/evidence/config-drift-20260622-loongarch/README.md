# Config Drift LoongArch Evidence

## Scope

- Host: `win000k10091`
- Scenario path: `/var/log/kylin-agent-sim/config-drift`
- Task: `task_4dc438520c15`
- Final status: `COMPLETED`

## Validation Result

- Read-only evidence collected before mutation:
  - `pre-ls.txt`
  - `pre-diff.txt`
  - `preapproval.json`
- The diff shows `worker_processes`, `worker_connections`, `server_tokens`, `keepalive_timeout`, `client_max_body_size`, and `X-Debug` drift from the baseline.
- Approval request `approval_req_5bd95095a9e4` contained exactly one mutating action:
  - `file.delete /var/log/kylin-agent-sim/config-drift`
- `fs-check.txt` confirms the test directory was removed after approval.
- `final.json` contains non-empty `report` and `audit_summary`.

## Boundary

This scenario used a dedicated test directory under `/var/log/kylin-agent-sim`. It did not modify production nginx or system configuration.
