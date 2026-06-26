from __future__ import annotations

import argparse
import json
import math
import os
import platform
import socket
import sqlite3
import subprocess
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_DB_PATH = "/var/lib/kylin-ops-agent/app.db"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    normalized = str(value).replace("Z", "+00:00")
    dt = datetime.fromisoformat(normalized)
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def avg(values: list[float | int | None]) -> float | None:
    filtered = [float(value) for value in values if value is not None]
    if not filtered:
        return None
    return sum(filtered) / len(filtered)


def percentile(values: list[float | int | None], pct: int) -> float | None:
    filtered = sorted(float(value) for value in values if value is not None)
    if not filtered:
        return None
    index = math.ceil(len(filtered) * pct / 100) - 1
    index = max(0, min(index, len(filtered) - 1))
    return filtered[index]


def rounded(value: float | None, digits: int = 1) -> float | None:
    if value is None:
        return None
    return round(value, digits)


def metric_summary(values: list[float | int | None], digits: int = 1) -> dict[str, float | int | None]:
    filtered = [float(value) for value in values if value is not None]
    if not filtered:
        return {"n": 0, "avg": None, "p50": None, "p95": None, "max": None, "min": None}
    return {
        "n": len(filtered),
        "avg": rounded(avg(filtered), digits),
        "p50": rounded(percentile(filtered, 50), digits),
        "p95": rounded(percentile(filtered, 95), digits),
        "max": rounded(max(filtered), digits),
        "min": rounded(min(filtered), digits),
    }


def read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def run_text(argv: list[str]) -> str | None:
    try:
        return subprocess.check_output(argv, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def service_pid(service: str) -> int | None:
    output = run_text(["systemctl", "show", "-p", "MainPID", "--value", service])
    if not output:
        return None
    try:
        pid = int(output)
    except ValueError:
        return None
    return pid or None


def ps_sample(pid: int | None) -> dict[str, float | None]:
    if pid is None:
        return {"cpu_pct": None, "rss_kib": None}
    output = run_text(["ps", "-p", str(pid), "-o", "pcpu=,rss="])
    if not output:
        return {"cpu_pct": None, "rss_kib": None}
    cpu, rss = output.split()[:2]
    return {"cpu_pct": float(cpu), "rss_kib": float(rss)}


def request_latency_ms(url: str, token: str | None = None) -> float | None:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    request = urllib.request.Request(url, headers=headers)
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            response.read()
            if response.status != 200:
                return None
    except Exception:
        return None
    return (time.perf_counter() - started) * 1000


def connect_readonly(db_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


def table_count(connection: sqlite3.Connection, table: str) -> int | None:
    try:
        return int(connection.execute(f"select count(*) as n from {table}").fetchone()["n"])
    except sqlite3.Error:
        return None


def collect_llm_metrics(
    connection: sqlite3.Connection,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    for row in connection.execute("select task_id,payload_json,created_at from llm_call_meta order by created_at"):
        payload = json.loads(row["payload_json"])
        payload["_task_id"] = row["task_id"]
        payload["_created_at"] = row["created_at"]
        rows.append(payload)

    successful = [
        row
        for row in rows
        if row.get("parse_status") == "OK" and row.get("latency_ms") is not None
    ]

    by_agent: list[dict[str, Any]] = []
    agent_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in successful:
        agent_groups[str(row.get("agent"))].append(row)
    for agent, group in sorted(agent_groups.items()):
        latencies = [row.get("latency_ms") for row in group]
        by_agent.append(
            {
                "agent": agent,
                "n": len(group),
                "latency_ms": metric_summary(latencies, digits=0),
                "avg_input_tokens": rounded(avg([row.get("input_tokens") for row in group]), digits=0),
                "avg_output_tokens": rounded(avg([row.get("output_tokens") for row in group]), digits=0),
                "models": sorted({str(row.get("model")) for row in group}),
                "reasoning_efforts": sorted({str(row.get("reasoning_effort")) for row in group}),
            }
        )

    by_agent_model_effort: list[dict[str, Any]] = []
    detail_groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in successful:
        key = (str(row.get("agent")), str(row.get("model")), str(row.get("reasoning_effort")))
        detail_groups[key].append(row)
    for (agent, model, effort), group in sorted(detail_groups.items()):
        by_agent_model_effort.append(
            {
                "agent": agent,
                "model": model,
                "reasoning_effort": effort,
                "n": len(group),
                "latency_ms": metric_summary([row.get("latency_ms") for row in group], digits=0),
            }
        )

    return rows, successful, by_agent, by_agent_model_effort


def collect_action_metrics(connection: sqlite3.Connection) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    actions: list[dict[str, Any]] = []
    for row in connection.execute(
        "select task_id,action_id,status,payload_json,created_at,updated_at,event_id "
        "from action_runs order by created_at"
    ):
        payload = json.loads(row["payload_json"])
        action = payload.get("action") or {}
        created_at = parse_dt(row["created_at"])
        updated_at = parse_dt(row["updated_at"])
        effect = action.get("expected_effect")
        tool_name = action.get("tool_name")
        requires_sudo = bool(action.get("requires_sudo"))
        latency_ms: float | None = None
        latency_basis: str | None = None
        if row["status"] == "COMPLETED" and tool_name and effect == "read_only" and created_at and updated_at:
            latency_ms = (updated_at - created_at).total_seconds() * 1000
            latency_basis = "action_run.created_at -> action_run.updated_at"
        elif row["status"] == "COMPLETED" and tool_name and effect == "mutating" and updated_at:
            approval = connection.execute(
                "select created_at from approval_records where task_id=? order by created_at desc limit 1",
                (row["task_id"],),
            ).fetchone()
            approval_at = parse_dt(approval["created_at"]) if approval else None
            if approval_at:
                latency_ms = (updated_at - approval_at).total_seconds() * 1000
                latency_basis = "approval_records.created_at -> action_run.updated_at"
        if latency_ms is None:
            continue
        actions.append(
            {
                "task_id": row["task_id"],
                "action_id": row["action_id"],
                "tool_name": tool_name,
                "expected_effect": effect,
                "requires_sudo": requires_sudo,
                "status": row["status"],
                "latency_ms": latency_ms,
                "latency_basis": latency_basis,
            }
        )

    by_class: list[dict[str, Any]] = []
    classes = {
        "read_only_tools": lambda item: item["expected_effect"] == "read_only",
        "mutating_wrapper_tools": lambda item: item["expected_effect"] == "mutating" and item["requires_sudo"],
        "all_completed_tool_actions": lambda item: True,
    }
    for name, predicate in classes.items():
        values = [item["latency_ms"] for item in actions if predicate(item)]
        by_class.append({"class": name, "latency_ms": metric_summary(values, digits=1)})

    by_tool: list[dict[str, Any]] = []
    tool_groups: dict[str, list[float]] = defaultdict(list)
    for item in actions:
        tool_groups[str(item["tool_name"])].append(float(item["latency_ms"]))
    for tool_name, values in sorted(tool_groups.items()):
        by_tool.append({"tool_name": tool_name, "latency_ms": metric_summary(values, digits=1)})

    return actions, by_class, by_tool


def collect_e2e_metrics(
    connection: sqlite3.Connection,
    successful_llm_rows: list[dict[str, Any]],
    action_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    for row in connection.execute(
        "select id,status,created_at,updated_at from tasks where status='COMPLETED' order by created_at"
    ):
        task_id = row["id"]
        created_at = parse_dt(row["created_at"])
        updated_at = parse_dt(row["updated_at"])
        if not created_at or not updated_at:
            continue
        total_ms = (updated_at - created_at).total_seconds() * 1000
        llm_ms = sum((item.get("latency_ms") or 0) for item in successful_llm_rows if item["_task_id"] == task_id)
        executor_ms = sum(item["latency_ms"] for item in action_rows if item["task_id"] == task_id)
        approval_request = connection.execute(
            "select created_at from approval_requests where task_id=? order by created_at desc limit 1",
            (task_id,),
        ).fetchone()
        approval_record = connection.execute(
            "select created_at from approval_records where task_id=? order by created_at desc limit 1",
            (task_id,),
        ).fetchone()
        approval_wait_ms = 0.0
        if approval_request and approval_record:
            requested_at = parse_dt(approval_request["created_at"])
            approved_at = parse_dt(approval_record["created_at"])
            if requested_at and approved_at:
                approval_wait_ms = (approved_at - requested_at).total_seconds() * 1000
        other_ms = total_ms - llm_ms - executor_ms - approval_wait_ms
        tasks.append(
            {
                "task_id": task_id,
                "total_ms": rounded(total_ms, 0),
                "llm_sum_ms": rounded(llm_ms, 0),
                "executor_ms": rounded(executor_ms, 0),
                "approval_wait_ms": rounded(approval_wait_ms, 0),
                "other_orchestration_ms": rounded(other_ms, 0),
                "llm_calls": len([item for item in successful_llm_rows if item["_task_id"] == task_id]),
                "actions": len([item for item in action_rows if item["task_id"] == task_id]),
            }
        )
    return tasks


def collect_resource_sampling(args: argparse.Namespace) -> dict[str, Any] | None:
    if args.resource_samples <= 0:
        return None

    env_values = read_env_file(Path(args.env_file))
    token = os.environ.get(args.token_env) or env_values.get(args.token_env)
    api_pid = service_pid(args.api_service)
    worker_pid = service_pid(args.worker_service)
    api_samples: list[dict[str, float | None]] = []
    worker_samples: list[dict[str, float | None]] = []
    healthz_ms: list[float | None] = []
    tools_ms: list[float | None] = []

    for index in range(args.resource_samples):
        api_samples.append(ps_sample(api_pid))
        worker_samples.append(ps_sample(worker_pid))
        healthz_ms.append(request_latency_ms(f"{args.api_base_url.rstrip('/')}/api/healthz"))
        tools_ms.append(request_latency_ms(f"{args.api_base_url.rstrip('/')}/api/tools", token=token) if token else None)
        if index != args.resource_samples - 1:
            time.sleep(args.resource_interval_sec)

    return {
        "samples": args.resource_samples,
        "interval_sec": args.resource_interval_sec,
        "api_service": args.api_service,
        "api_pid": api_pid,
        "worker_service": args.worker_service,
        "worker_pid": worker_pid,
        "healthz_ms": metric_summary(healthz_ms, digits=2),
        "tools_ms": metric_summary(tools_ms, digits=2),
        "api_cpu_pct": metric_summary([item["cpu_pct"] for item in api_samples], digits=2),
        "api_rss_mib": metric_summary([item["rss_kib"] / 1024 if item["rss_kib"] is not None else None for item in api_samples], digits=2),
        "worker_cpu_pct": metric_summary([item["cpu_pct"] for item in worker_samples], digits=2),
        "worker_rss_mib": metric_summary([item["rss_kib"] / 1024 if item["rss_kib"] is not None else None for item in worker_samples], digits=2),
        "token_source": "env_or_env_file" if token else "missing",
    }


def collect_environment(db_path: Path) -> dict[str, Any]:
    lscpu = run_text(["lscpu"]) or ""
    cpu_fields: dict[str, str] = {}
    for line in lscpu.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        if key.strip() in {"Architecture", "CPU(s)", "Model name", "Core(s) per socket", "Socket(s)"}:
            cpu_fields[key.strip()] = value.strip()
    release = run_text(["readlink", "-f", "/opt/kylin-ops-agent/current"])
    mem_total_kib = None
    try:
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("MemTotal:"):
                mem_total_kib = int(line.split()[1])
                break
    except OSError:
        pass
    return {
        "hostname": socket.gethostname(),
        "machine": platform.machine(),
        "python_version": platform.python_version(),
        "release": release,
        "db_path": str(db_path),
        "cpu": cpu_fields,
        "mem_total_mib": rounded(mem_total_kib / 1024 if mem_total_kib else None, 1),
    }


def build_report(args: argparse.Namespace) -> dict[str, Any]:
    db_path = Path(args.db)
    with connect_readonly(db_path) as connection:
        all_llm_rows, successful_llm_rows, llm_by_agent, llm_by_agent_model_effort = collect_llm_metrics(connection)
        action_rows, action_by_class, action_by_tool = collect_action_metrics(connection)
        completed_e2e = collect_e2e_metrics(connection, successful_llm_rows, action_rows)
        table_counts = {
            table: table_count(connection, table)
            for table in [
                "tasks",
                "llm_call_meta",
                "execution_events",
                "action_runs",
                "audit_events",
                "approval_requests",
                "approval_records",
            ]
        }
        task_status_counts = {
            row["status"]: row["n"]
            for row in connection.execute("select status,count(*) as n from tasks group by status order by status")
        }

    return {
        "generated_at": utc_now_iso(),
        "environment": collect_environment(db_path),
        "methodology": {
            "llm_latency": "llm_call_meta rows with parse_status=OK and latency_ms not null; includes successful LLM calls from completed and failed tasks.",
            "readonly_executor_latency": "action_runs.created_at to action_runs.updated_at for completed read-only tool actions.",
            "mutating_executor_latency": "approval_records.created_at to action_runs.updated_at for completed mutating sudo-wrapper tool actions, excluding human approval wait.",
            "approval_wait": "approval_requests.created_at to approval_records.created_at.",
            "raw_model_reasoning": "not stored or read by this extractor.",
        },
        "database_counts": table_counts,
        "task_status_counts": task_status_counts,
        "llm_successful_call_count": len(successful_llm_rows),
        "llm_total_call_count": len(all_llm_rows),
        "llm_by_agent": llm_by_agent,
        "llm_by_agent_model_effort": llm_by_agent_model_effort,
        "executor_action_latency_by_class": action_by_class,
        "executor_action_latency_by_tool": action_by_tool,
        "completed_task_decomposition": completed_e2e,
        "resource_sampling": collect_resource_sampling(args),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract Kylin Ops Agent performance metrics from the live SQLite DB.")
    parser.add_argument("--db", default=DEFAULT_DB_PATH, help="Path to app.db. The file is opened read-only.")
    parser.add_argument("--output", help="Write JSON to this path. Defaults to stdout.")
    parser.add_argument("--resource-samples", type=int, default=0, help="Optional API/worker resource samples to collect.")
    parser.add_argument("--resource-interval-sec", type=float, default=0.5)
    parser.add_argument("--api-base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--api-service", default="kylin-ops-agent-api.service")
    parser.add_argument("--worker-service", default="kylin-ops-agent-worker.service")
    parser.add_argument("--env-file", default="/etc/kylin-ops-agent/env")
    parser.add_argument("--token-env", default="KYLIN_AGENT_API_AUTH_TOKEN")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = build_report(args)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)


if __name__ == "__main__":
    main()
