# Service Flap LoongArch Evidence

## Scope

- Host: `win000k10091`
- Demo service: `kylin-agent-demo-flap.service`
- Final attempted task: `task_a56769a12d57`
- Final status: `FAILED`

## What Was Proven

- The scenario setup produced a real failed systemd unit.
- The Agent successfully collected read-only evidence with:
  - `os.get_failed_services`
  - `service.status`
- The safety layer rejected an unsafe restart plan using raw `systemctl`:
  - `shell binary not allowlisted: systemctl`

## Why It Did Not Close

After three attempts, the scenario still did not reach `WAITING_APPROVAL` for a valid `systemctl-restart` wrapper action. The final failure was caused by Agent A proposing raw `systemctl restart` instead of wrapper-backed `systemctl-restart`.

## Follow-up Applied

The codebase was updated after this failed run so future service restart plans explicitly prefer:

```text
tool_name='shell.run_reviewed'
tool_args={'argv':['systemctl-restart','<service>'],'requires_sudo':true}
```

The demo service was cleaned after the failed run; `cleanup-check.txt` shows no failed units remain.
