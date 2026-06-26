from __future__ import annotations

import asyncio
import difflib
import json
import heapq
import os
import pwd
import re
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, Any, Awaitable, Callable

from pydantic import BaseModel, Field

from .config import Settings
from .domain import Action, ActionType, ExpectedEffect, redact_secrets

if TYPE_CHECKING:
    from .storage import Repository


META_CHARS = re.compile(r"[;&|`]")
BLOCKED_BINARIES = {"bash", "curl", "env", "ftp", "nc", "node", "perl", "php", "python", "python3", "ruby", "scp", "sftp", "sh", "ssh", "telnet", "wget"}


class EmptyArgs(BaseModel):
    pass


class LargeFilesArgs(BaseModel):
    path: str = "/var/log"
    limit: int = 12


class RecentJournalArgs(BaseModel):
    lines: int = 80


class ServiceStatusArgs(BaseModel):
    name: str


class ServiceRestartArgs(BaseModel):
    service: str


class FilePathArgs(BaseModel):
    path: str


class FileBackupArgs(BaseModel):
    path: str
    backup_path: str


class FileDiffArgs(BaseModel):
    left: str
    right: str


class ShellArgs(BaseModel):
    argv: list[str]
    cwd: str = "/"
    timeout_sec: int = 30
    requires_sudo: bool = False


class RagSearchArgs(BaseModel):
    query: str
    limit: int = 5


class RagOpenArgs(BaseModel):
    chunk_id: str


class AuditQueryArgs(BaseModel):
    task_id: str


class GenericToolOutput(BaseModel):
    summary: str
    redacted_excerpt: str | None = None
    structured_output_json: dict[str, Any] | list[Any] | None = None
    evidence_tags: list[str] = Field(default_factory=list)


@dataclass
class ToolResult:
    command: list[str]
    cwd: str
    stdout: str
    stderr: str
    exit_code: int
    run_as: str = "kylin-agent"
    tool_name: str | None = None
    file_change_summary: str | None = None
    structured_output_json: dict[str, Any] | list[Any] | None = None
    summary: str = ""
    redacted_excerpt: str | None = None
    evidence_tags: list[str] = field(default_factory=list)


CommandResult = ToolResult


@dataclass
class ToolSpec:
    name: str
    description: str
    version: str
    args_model: type[BaseModel]
    output_model: type[BaseModel]
    effect: ExpectedEffect
    privileged: bool
    risk_tags: list[str]
    allowed_paths: list[str]
    redaction_policy: str
    handler: Callable[[BaseModel], Awaitable[ToolResult]]

    def contract_view(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "args_schema": self.args_model.model_json_schema(),
            "output_schema": self.output_model.model_json_schema(),
            "effect": self.effect.value,
            "privileged": self.privileged,
            "risk_tags": self.risk_tags,
            "allowed_paths": self.allowed_paths,
            "redaction_policy": self.redaction_policy,
        }


class ToolRunner:
    def __init__(
        self,
        settings: Settings,
        repository: "Repository",
    ) -> None:
        self.settings = settings
        self.repository = repository
        self.registry: dict[str, ToolSpec] = {}
        self._register_tools()

    def _register_tools(self) -> None:
        self._register("os.get_system_overview", "Collect uname, current user and os-release.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["host_context"], ["/etc/os-release"], "summary", self._get_system_overview)
        self._register("os.get_disk_usage", "Inspect filesystem and journal disk usage.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["disk", "journal"], ["/", "/var/log"], "summary", self._get_disk_usage)
        self._register("os.find_large_files", "Scan large files below a directory.", LargeFilesArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["disk", "files"], self.settings.allowed_rw_roots, "summary", self._find_large_files_from_args)
        self._register("os.get_zombie_processes", "List zombie processes.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["process"], ["/proc"], "summary", self._get_zombie_processes)
        self._register("os.get_open_ports", "List listening ports.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["network"], ["/proc"], "summary", self._get_open_ports)
        self._register("os.get_failed_services", "List failed systemd services.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["service"], ["/etc/systemd", "/run/systemd"], "summary", self._get_failed_services)
        self._register("os.get_recent_journal", "Read recent journal lines.", RecentJournalArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["journal"], ["/var/log/journal"], "summary", self._get_recent_journal)
        self._register("service.status", "Read a systemd service status through the reviewed executor lane.", ServiceStatusArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, True, ["service", "sudo"], ["/etc/systemd"], "summary", self._service_status)
        self._register("service.restart", "Restart a systemd service through the wrapper lane after review and approval.", ServiceRestartArgs, GenericToolOutput, ExpectedEffect.MUTATING, True, ["service", "restart", "sudo"], ["/etc/systemd"], "summary", self._service_restart)
        self._register("file.read", "Read a text file.", FilePathArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["file"], self.settings.allowed_rw_roots, "excerpt", self._file_read_from_args)
        self._register("file.delete", "Delete a file or directory tree under allowed roots after review and approval through the wrapper lane.", FilePathArgs, GenericToolOutput, ExpectedEffect.MUTATING, True, ["file", "delete", "sudo"], self.settings.allowed_rw_roots, "summary", self._file_delete_from_args)
        self._register("file.stat", "Read file metadata for an allowed path.", FilePathArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["file"], self.settings.allowed_rw_roots, "summary", self._file_stat_from_args)
        self._register("file.backup", "Copy a file to a backup destination through wrapper.", FileBackupArgs, GenericToolOutput, ExpectedEffect.MUTATING, True, ["file", "backup", "sudo"], self.settings.allowed_rw_roots, "summary", self._file_backup_from_args)
        self._register("file.diff", "Produce a unified diff for two files through wrapper.", FileDiffArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, True, ["file", "diff", "sudo"], self.settings.allowed_rw_roots, "excerpt", self._file_diff_from_args)
        self._register("shell.run_readonly", "Execute reviewed readonly argv without shell=True.", ShellArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["shell", "readonly"], ["/"], "summary", self._shell_run_readonly)
        self._register("shell.run_reviewed", "Execute reviewed wrapper-backed sudo argv without shell=True.", ShellArgs, GenericToolOutput, ExpectedEffect.MUTATING, True, ["shell", "sudo"], ["/"], "summary", self._shell_run_reviewed)
        self._register("audit.query_trace", "Read task timeline from audit storage.", AuditQueryArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["audit"], [self.settings.runtime_data_dir], "summary", self._audit_query_trace)
        self._register("rag.search_docs", "Search indexed RAG chunks.", RagSearchArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["rag"], self.settings.rag_source_paths, "excerpt", self._rag_search_docs)
        self._register("rag.open_doc_chunk", "Open a single indexed RAG chunk.", RagOpenArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["rag"], self.settings.rag_source_paths, "excerpt", self._rag_open_doc_chunk)
        self._register("kylin.get_os_release", "Read /etc/os-release.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["kylin"], ["/etc/os-release"], "excerpt", self._kylin_get_os_release)
        self._register("kylin.get_arch", "Read system architecture.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, False, ["kylin"], ["/proc"], "summary", self._kylin_get_arch)
        self._register("kylin.get_panshi_mode", "Read mm-cli status through wrapper.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, True, ["kylin", "sudo"], ["/"], "summary", self._kylin_get_panshi_mode)
        self._register("kylin.get_maintenance_mode", "Read mm-cli maintenance status through wrapper.", EmptyArgs, GenericToolOutput, ExpectedEffect.READ_ONLY, True, ["kylin", "sudo"], ["/"], "summary", self._kylin_get_maintenance_mode)

    def _register(
        self,
        name: str,
        description: str,
        args_model: type[BaseModel],
        output_model: type[BaseModel],
        effect: ExpectedEffect,
        privileged: bool,
        risk_tags: list[str],
        allowed_paths: list[str],
        redaction_policy: str,
        handler: Callable[[BaseModel], Awaitable[ToolResult]],
    ) -> None:
        self.registry[name] = ToolSpec(
            name=name,
            description=description,
            version="1.0",
            args_model=args_model,
            output_model=output_model,
            effect=effect,
            privileged=privileged,
            risk_tags=risk_tags,
            allowed_paths=allowed_paths,
            redaction_policy=redaction_policy,
            handler=handler,
        )

    def list_tool_contracts(self) -> list[dict[str, Any]]:
        return [spec.contract_view() for spec in self.registry.values()]

    def list_readonly_tool_contracts(self) -> list[dict[str, Any]]:
        return [
            spec.contract_view()
            for spec in self.registry.values()
            if spec.effect == ExpectedEffect.READ_ONLY
        ]

    def get_tool_spec(self, tool_name: str) -> ToolSpec:
        spec = self.registry.get(tool_name)
        if spec is None:
            raise KeyError(f"unsupported tool: {tool_name}")
        return spec

    def preflight_action(self, action: Action) -> str | None:
        try:
            if action.type == ActionType.TOOL:
                tool_name = action.tool_name or ""
                spec = self.registry.get(tool_name)
                if spec is None:
                    raise ValueError(f"unsupported tool: {tool_name}")
                if spec.effect != action.expected_effect:
                    raise PermissionError(f"tool effect mismatch for {tool_name}")
                if spec.privileged != action.requires_sudo:
                    raise PermissionError(f"tool privilege mismatch for {tool_name}")
                merged_tool_args = self._merged_tool_args(action)
                parsed_args = spec.args_model.model_validate(merged_tool_args)
                self._preflight_tool_paths(tool_name, parsed_args)
                if tool_name == "shell.run_readonly":
                    if parsed_args.requires_sudo:
                        raise PermissionError("shell.run_readonly cannot request sudo")
                    self._validate_shell_command(parsed_args.argv, action.expected_effect, False)
                elif tool_name == "shell.run_reviewed":
                    if not parsed_args.requires_sudo:
                        raise PermissionError("shell.run_reviewed must require sudo")
                    self._validate_shell_command(parsed_args.argv, action.expected_effect, True)
            else:
                self._validate_shell_command(action.argv, action.expected_effect, action.requires_sudo)
        except Exception as exc:  # noqa: BLE001
            return str(exc)
        return None

    def _preflight_tool_paths(self, tool_name: str, parsed_args: BaseModel) -> None:
        if tool_name in {"file.read", "file.stat", "file.delete"}:
            self._resolve_allowed_path(getattr(parsed_args, "path"))
            return
        if tool_name == "file.backup":
            self._resolve_allowed_path(getattr(parsed_args, "path"))
            self._resolve_allowed_path(getattr(parsed_args, "backup_path"), must_exist=False)
            return
        if tool_name == "file.diff":
            self._resolve_allowed_path(getattr(parsed_args, "left"))
            self._resolve_allowed_path(getattr(parsed_args, "right"))
            return
        if tool_name == "os.find_large_files":
            self._resolve_allowed_path(getattr(parsed_args, "path"))

    def _allowed_roots(self) -> list[Path]:
        return [Path(root).expanduser().resolve() for root in self.settings.allowed_rw_roots]

    def _resolve_allowed_path(self, path: str, *, must_exist: bool = True) -> Path:
        candidate = Path(path).expanduser()
        if META_CHARS.search(path) or ".." in candidate.parts:
            raise PermissionError(f"unsafe path: {path}")
        try:
            resolved = candidate.resolve(strict=must_exist)
        except FileNotFoundError as exc:
            raise PermissionError(f"path not found: {path}") from exc
        for root in self._allowed_roots():
            try:
                resolved.relative_to(root)
                return resolved
            except ValueError:
                continue
        raise PermissionError(f"path outside allowed roots: {path}")

    def _assert_not_allowed_root(self, path: Path) -> None:
        for root in self._allowed_roots():
            if path == root:
                raise PermissionError(f"refusing to mutate allowed root directly: {path}")

    async def execute_action(self, action: Action) -> ToolResult:
        if action.type == ActionType.TOOL:
            return await self._execute_tool_action(action)
        return await self.run_shell(
            action.argv,
            action.cwd,
            action.timeout_sec,
            action.requires_sudo,
            expected_effect=action.expected_effect,
            tool_name="shell.run_reviewed" if action.requires_sudo else "shell.run_readonly",
        )

    async def _execute_tool_action(self, action: Action) -> ToolResult:
        tool_name = action.tool_name or ""
        spec = self.registry.get(tool_name)
        if spec is None:
            raise ValueError(f"unsupported tool: {tool_name}")
        if spec.effect != action.expected_effect:
            raise PermissionError(f"tool effect mismatch for {tool_name}")
        if spec.privileged != action.requires_sudo:
            raise PermissionError(f"tool privilege mismatch for {tool_name}")
        tool_args = self._merged_tool_args(action)
        result = await self.execute_tool(tool_name, tool_args)
        result.tool_name = tool_name
        return result

    def _merged_tool_args(self, action: Action) -> dict[str, Any]:
        tool_args = dict(action.tool_args)
        if action.tool_name in {"shell.run_readonly", "shell.run_reviewed"}:
            if action.argv and "argv" not in tool_args:
                tool_args["argv"] = action.argv
            tool_args.setdefault("cwd", action.cwd)
            tool_args.setdefault("timeout_sec", action.timeout_sec)
            tool_args.setdefault("requires_sudo", action.requires_sudo)
        return tool_args

    async def execute_tool(self, tool_name: str, tool_args: dict[str, Any]) -> ToolResult:
        spec = self.registry.get(tool_name)
        if spec is None:
            raise ValueError(f"unsupported tool: {tool_name}")
        parsed_args = spec.args_model.model_validate(tool_args)
        result = await spec.handler(parsed_args)
        spec.output_model.model_validate(
            {
                "summary": result.summary or tool_name,
                "redacted_excerpt": result.redacted_excerpt,
                "structured_output_json": result.structured_output_json,
                "evidence_tags": result.evidence_tags,
            }
        )
        result.tool_name = tool_name
        return result

    async def run_shell(
        self,
        argv: list[str],
        cwd: str,
        timeout_sec: int,
        requires_sudo: bool,
        *,
        expected_effect: ExpectedEffect,
        tool_name: str | None = None,
    ) -> ToolResult:
        if not argv:
            raise ValueError("argv must not be empty")
        argv = self._normalize_shell_argv(argv)
        self._validate_shell_command(argv, expected_effect, requires_sudo)
        command = argv
        run_as = pwd.getpwuid(os.getuid()).pw_name
        if requires_sudo:
            command = ["sudo", "-n", self.settings.sudo_wrapper_path, *argv]
            run_as = "root"
        process = await asyncio.create_subprocess_exec(
            *command,
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout_bytes, stderr_bytes = await asyncio.wait_for(process.communicate(), timeout=timeout_sec)
        except TimeoutError:
            process.kill()
            await process.communicate()
            raise TimeoutError(f"command timeout after {timeout_sec}s: {' '.join(command)}") from None

        stdout = stdout_bytes.decode("utf-8", errors="replace")[: self.settings.artifact_size_limit]
        stderr = stderr_bytes.decode("utf-8", errors="replace")[: self.settings.artifact_size_limit]
        return ToolResult(
            command=command,
            cwd=cwd,
            stdout=stdout,
            stderr=stderr,
            exit_code=process.returncode or 0,
            run_as=run_as,
            tool_name=tool_name,
            summary=f"{' '.join(argv)} exited with {process.returncode or 0}",
            redacted_excerpt=redact_secrets(stdout or stderr)[:400],
            structured_output_json={"argv": argv, "exit_code": process.returncode or 0},
            evidence_tags=["shell"],
        )

    def _validate_shell_command(
        self,
        argv: list[str],
        expected_effect: ExpectedEffect,
        requires_sudo: bool,
    ) -> None:
        argv = self._normalize_shell_argv(argv)
        binary = argv[0]
        if binary in BLOCKED_BINARIES:
            raise PermissionError(f"blocked shell binary: {binary}")
        for token in argv:
            if META_CHARS.search(token) or "$(" in token or ".." == token:
                raise PermissionError(f"unsafe shell token: {token}")
        allowlist = self.settings.shell_reviewed_allowlist if expected_effect == ExpectedEffect.MUTATING else self.settings.shell_readonly_allowlist
        if binary not in allowlist and binary not in {"systemctl-status", "systemctl-restart", "file-delete", "file-stat", "file-backup", "file-diff", "journal-vacuum-days", "journal-disk-usage", "journal-tail", "mm-cli-status", "mm-cli-maintenance-status"}:
            raise PermissionError(f"shell binary not allowlisted: {binary}")
        if requires_sudo and expected_effect == ExpectedEffect.READ_ONLY and binary not in {"systemctl-status", "file-stat", "file-diff", "mm-cli-status", "mm-cli-maintenance-status", "journal-disk-usage"}:
            raise PermissionError("sudo readonly shell must use wrapper-backed commands")

    def _normalize_shell_argv(self, argv: list[str]) -> list[str]:
        normalized = [str(item) for item in argv]
        if normalized and normalized[0].startswith("/"):
            normalized[0] = Path(normalized[0]).name
        return normalized

    async def _get_system_overview(self, _: EmptyArgs) -> ToolResult:
        os_release = Path("/etc/os-release").read_text(encoding="utf-8", errors="replace")
        uname = await self.run_shell(["uname", "-a"], "/", 10, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="os.get_system_overview")
        whoami = await self.run_shell(["whoami"], "/", 10, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="os.get_system_overview")
        stdout = f"{uname.stdout.strip()}\n\n{whoami.stdout.strip()}\n\n{os_release}"
        return ToolResult(
            ["os.get_system_overview"],
            "/",
            stdout,
            "",
            0,
            summary="Collected uname, current user and os-release.",
            redacted_excerpt=redact_secrets(stdout)[:400],
            structured_output_json={"uname": uname.stdout.strip(), "current_user": whoami.stdout.strip(), "os_release": os_release},
            evidence_tags=["host_context"],
        )

    async def _get_disk_usage(self, _: EmptyArgs) -> ToolResult:
        df = await self.run_shell(["df", "-h"], "/", 20, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="os.get_disk_usage")
        # journal disk usage needs privileged read; route through the audited sudo wrapper
        # verb (fixed `journalctl --disk-usage`, no arg passthrough) instead of a raw call,
        # so kylin-agent obtains it via the same minimal-privilege lane as other sudo reads.
        journal = await self.run_shell(["journal-disk-usage"], "/", 20, True, expected_effect=ExpectedEffect.READ_ONLY, tool_name="os.get_disk_usage")
        journal_stdout = journal.stdout.strip()
        journal_stderr = journal.stderr.strip()
        journal_exit_code = journal.exit_code
        journal_note = None
        if journal.exit_code != 0 and any(
            marker in journal_stderr
            for marker in (
                "No journal files were opened due to insufficient permissions.",
                "You are currently not seeing messages from other users and the system.",
                "Permission denied",
            )
        ):
            journal_note = "journal disk usage unavailable: insufficient permissions"
            journal_stdout = journal_note
            journal_stderr = ""
            journal_exit_code = 0
        stdout = "\n\n".join(part for part in [df.stdout.strip(), journal_stdout] if part).strip()
        stderr = "\n".join(part for part in [df.stderr.strip(), journal_stderr] if part)
        return ToolResult(
            ["os.get_disk_usage"],
            "/",
            stdout,
            stderr,
            max(df.exit_code, journal_exit_code),
            summary=(
                "Collected filesystem and journal disk usage."
                if journal_note is None
                else "Collected filesystem disk usage; journal disk usage unavailable without journal permissions."
            ),
            redacted_excerpt=redact_secrets(stdout)[:400],
            structured_output_json={
                "df": df.stdout,
                "journal_disk_usage": journal.stdout,
                "journal_note": journal_note,
                "journal_error": journal.stderr or None,
            },
            evidence_tags=["disk", "journal"],
        )

    async def _find_large_files_from_args(self, tool_args: LargeFilesArgs) -> ToolResult:
        return await self._find_large_files(tool_args.path, tool_args.limit)

    async def _find_large_files(self, root: str, limit: int) -> ToolResult:
        base = self._resolve_allowed_path(root)
        if not base.exists():
            return ToolResult(["os.find_large_files"], root, "", f"path not found: {root}", 1, summary=f"path not found: {root}")

        def _scan_top_files(scan_root: Path, top_n: int) -> list[dict[str, Any]]:
            heap: list[tuple[int, str]] = []
            for path, _, files in os.walk(scan_root):
                for name in files:
                    full = Path(path) / name
                    try:
                        entry = (full.stat().st_size, str(full))
                    except OSError:
                        continue
                    if len(heap) < top_n:
                        heapq.heappush(heap, entry)
                    else:
                        heapq.heappushpop(heap, entry)
            return [
                {"size_bytes": size, "path": path}
                for size, path in sorted(heap, reverse=True)
            ]

        top_rows = await asyncio.to_thread(_scan_top_files, base, limit)
        lines = [f"{row['size_bytes']}\t{row['path']}" for row in top_rows]
        return ToolResult(
            ["os.find_large_files"],
            root,
            "\n".join(lines),
            "",
            0,
            summary=f"Found top {len(top_rows)} large files under {root}.",
            redacted_excerpt=redact_secrets("\n".join(lines))[:400],
            structured_output_json=top_rows,
            evidence_tags=["disk", "files"],
        )

    async def _get_zombie_processes(self, _: EmptyArgs) -> ToolResult:
        ps = await self.run_shell(["ps", "-eo", "pid,ppid,stat,comm"], "/", 20, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="os.get_zombie_processes")
        zombies = [line for line in ps.stdout.splitlines() if " Z" in f" {line} " or "\tZ" in line]
        output = "\n".join(zombies) or "no zombies found"
        return ToolResult(["os.get_zombie_processes"], "/", output, ps.stderr, ps.exit_code, summary="Collected zombie process list.", redacted_excerpt=output[:400], structured_output_json={"zombies": zombies}, evidence_tags=["process"])

    async def _get_open_ports(self, _: EmptyArgs) -> ToolResult:
        result = await self.run_shell(["ss", "-ltnup"], "/", 20, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="os.get_open_ports")
        result.summary = "Collected listening ports."
        result.evidence_tags = ["network"]
        return result

    async def _get_failed_services(self, _: EmptyArgs) -> ToolResult:
        result = await self.run_shell(["systemctl", "--failed", "--no-pager", "--plain"], "/", 20, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="os.get_failed_services")
        result.summary = "Collected failed services."
        result.evidence_tags = ["service"]
        result.structured_output_json = {"services": [line for line in result.stdout.splitlines() if line.strip()]}
        return result

    async def _get_recent_journal(self, tool_args: RecentJournalArgs) -> ToolResult:
        result = await self.run_shell(["journalctl", "-n", str(tool_args.lines), "--no-pager"], "/", 30, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="os.get_recent_journal")
        journal_note = None
        if result.exit_code != 0 and any(
            marker in result.stderr
            for marker in (
                "No journal files were opened due to insufficient permissions.",
                "You are currently not seeing messages from other users and the system.",
                "Permission denied",
            )
        ):
            journal_note = "recent journal unavailable: insufficient permissions"
            result.stdout = journal_note
            result.stderr = ""
            result.exit_code = 0
            result.redacted_excerpt = journal_note
        result.summary = (
            f"Collected recent journal lines: {tool_args.lines}."
            if journal_note is None
            else "Recent journal unavailable without journal permissions."
        )
        result.evidence_tags = ["journal"]
        result.structured_output_json = {
            "lines": tool_args.lines,
            "journal": result.stdout,
            "journal_note": journal_note,
        }
        return result

    async def _service_status(self, tool_args: ServiceStatusArgs) -> ToolResult:
        service_name = tool_args.name
        result = await self.run_shell(["systemctl-status", service_name], "/", 30, True, expected_effect=ExpectedEffect.READ_ONLY, tool_name="service.status")
        systemctl_exit_code = result.exit_code
        result.exit_code = 0
        result.summary = f"Collected service status for {service_name}."
        result.evidence_tags = ["service"]
        result.structured_output_json = {
            "service": service_name,
            "status_excerpt": (result.stdout or result.stderr)[:600],
            "systemctl_exit_code": systemctl_exit_code,
        }
        return result

    async def _service_restart(self, tool_args: ServiceRestartArgs) -> ToolResult:
        service_name = tool_args.service.strip()
        if not service_name:
            raise ValueError("service is required")
        result = await self.run_shell(["systemctl-restart", service_name], "/", 30, True, expected_effect=ExpectedEffect.MUTATING, tool_name="service.restart")
        summary = f"Restarted service {service_name}." if result.exit_code == 0 else f"Failed to restart service {service_name}."
        result.summary = summary
        result.redacted_excerpt = summary
        result.structured_output_json = {
            "service": service_name,
            "exit_code": result.exit_code,
            "stdout_excerpt": result.stdout[:600],
            "stderr_excerpt": result.stderr[:600],
        }
        result.evidence_tags = ["service", "restart"]
        result.file_change_summary = summary
        return result

    async def _file_read_from_args(self, tool_args: FilePathArgs) -> ToolResult:
        return await self._file_read(tool_args.path)

    async def _file_read(self, path: str) -> ToolResult:
        resolved = self._resolve_allowed_path(path)
        limit = self.settings.artifact_size_limit
        with resolved.open("rb") as handle:
            raw = handle.read(limit + 1)
        truncated = len(raw) > limit
        excerpt = raw[:limit].decode("utf-8", errors="replace")
        return ToolResult(
            ["file.read", str(resolved)],
            str(resolved.parent),
            excerpt,
            "",
            0,
            summary=f"Read file {resolved}.",
            redacted_excerpt=redact_secrets(excerpt)[:400],
            structured_output_json={
                "path": str(resolved),
                "content_excerpt": excerpt,
                "bytes_read": min(len(raw), limit),
                "truncated": truncated,
            },
            evidence_tags=["file"],
        )

    async def _file_delete_from_args(self, tool_args: FilePathArgs) -> ToolResult:
        resolved = self._resolve_allowed_path(tool_args.path)
        self._assert_not_allowed_root(resolved)
        deleted_type = "directory" if resolved.is_dir() and not resolved.is_symlink() else "file"
        result = await self.run_shell(["file-delete", str(resolved)], "/", 30, True, expected_effect=ExpectedEffect.MUTATING, tool_name="file.delete")
        summary = f"Deleted {deleted_type} {resolved}."
        result.summary = summary
        result.redacted_excerpt = summary
        result.structured_output_json = {"path": str(resolved), "deleted_type": deleted_type}
        result.evidence_tags = ["file", "delete"]
        result.file_change_summary = summary
        return result

    async def _file_stat_from_args(self, tool_args: FilePathArgs) -> ToolResult:
        resolved = self._resolve_allowed_path(tool_args.path)
        stat = resolved.stat()
        is_dir = resolved.is_dir()
        stdout = "\n".join(
            [
                f"path={resolved}",
                f"size={stat.st_size}",
                f"mode={oct(stat.st_mode)}",
                f"mtime={stat.st_mtime}",
                f"is_dir={str(is_dir).lower()}",
            ]
        )
        return ToolResult(
            ["file.stat", str(resolved)],
            str(resolved.parent),
            stdout,
            "",
            0,
            summary=f"Collected file stat for {resolved}.",
            redacted_excerpt=stdout[:400],
            structured_output_json={
                "path": str(resolved),
                "size_bytes": stat.st_size,
                "mode": oct(stat.st_mode),
                "mtime": stat.st_mtime,
                "is_dir": is_dir,
            },
            evidence_tags=["file"],
        )

    async def _file_backup_from_args(self, tool_args: FileBackupArgs) -> ToolResult:
        result = await self.run_shell(["file-backup", tool_args.path, tool_args.backup_path], "/", 30, True, expected_effect=ExpectedEffect.MUTATING, tool_name="file.backup")
        result.summary = f"Created backup for {tool_args.path}."
        result.evidence_tags = ["file", "backup"]
        result.file_change_summary = result.stdout.strip() or result.stderr.strip()
        return result

    async def _file_diff_from_args(self, tool_args: FileDiffArgs) -> ToolResult:
        result = await self.run_shell(["file-diff", tool_args.left, tool_args.right], "/", 30, True, expected_effect=ExpectedEffect.READ_ONLY, tool_name="file.diff")
        result.summary = f"Diffed {tool_args.left} and {tool_args.right}."
        result.evidence_tags = ["file", "diff"]
        result.structured_output_json = {"left": tool_args.left, "right": tool_args.right, "unified_diff": result.stdout[:4000]}
        return result

    async def _shell_run_readonly(self, tool_args: ShellArgs) -> ToolResult:
        if tool_args.requires_sudo:
            raise PermissionError("shell.run_readonly cannot request sudo")
        return await self.run_shell(tool_args.argv, tool_args.cwd, tool_args.timeout_sec, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="shell.run_readonly")

    async def _shell_run_reviewed(self, tool_args: ShellArgs) -> ToolResult:
        if not tool_args.requires_sudo:
            raise PermissionError("shell.run_reviewed must require sudo")
        return await self.run_shell(tool_args.argv, tool_args.cwd, tool_args.timeout_sec, True, expected_effect=ExpectedEffect.MUTATING, tool_name="shell.run_reviewed")

    async def _audit_query_trace(self, tool_args: AuditQueryArgs) -> ToolResult:
        events = [event.model_dump(mode="json") for event in self.repository.task_timeline(tool_args.task_id)]
        payload = json.dumps(events, ensure_ascii=False)
        return ToolResult(["audit.query_trace"], "/", payload, "", 0, summary=f"Loaded audit trace for {tool_args.task_id}.", redacted_excerpt=payload[:400], structured_output_json=events, evidence_tags=["audit"])

    async def _rag_search_docs(self, tool_args: RagSearchArgs) -> ToolResult:
        chunks = [
            {
                "chunk_id": chunk.chunk_id,
                "source_path": chunk.source_path,
                "title": chunk.title,
                "heading_path": chunk.heading_path,
                "content": chunk.content,
                "chunk_hash": chunk.chunk_hash,
            }
            for chunk in self.repository.search_rag(tool_args.query, limit=tool_args.limit)
        ]
        payload = json.dumps(chunks, ensure_ascii=False)
        return ToolResult(["rag.search_docs"], "/", payload, "", 0, summary=f"Found {len(chunks)} RAG chunks.", redacted_excerpt=payload[:400], structured_output_json=chunks, evidence_tags=["rag"])

    async def _rag_open_doc_chunk(self, tool_args: RagOpenArgs) -> ToolResult:
        chunk = self.repository.open_rag_chunk(tool_args.chunk_id)
        payload = json.dumps(chunk.model_dump(mode="json") if chunk else {}, ensure_ascii=False)
        return ToolResult(["rag.open_doc_chunk"], "/", payload, "", 0, summary=f"Opened RAG chunk {tool_args.chunk_id}.", redacted_excerpt=payload[:400], structured_output_json=chunk.model_dump(mode="json") if chunk else {}, evidence_tags=["rag"])

    async def _kylin_get_os_release(self, _: EmptyArgs) -> ToolResult:
        content = Path("/etc/os-release").read_text(encoding="utf-8", errors="replace")
        return ToolResult(["kylin.get_os_release"], "/", content, "", 0, summary="Read /etc/os-release.", redacted_excerpt=content[:400], structured_output_json={"os_release": content}, evidence_tags=["kylin"])

    async def _kylin_get_arch(self, _: EmptyArgs) -> ToolResult:
        result = await self.run_shell(["uname", "-m"], "/", 10, False, expected_effect=ExpectedEffect.READ_ONLY, tool_name="kylin.get_arch")
        result.summary = "Collected architecture."
        result.evidence_tags = ["kylin"]
        return result

    async def _kylin_get_panshi_mode(self, _: EmptyArgs) -> ToolResult:
        result = await self.run_shell(["mm-cli-status"], "/", 15, True, expected_effect=ExpectedEffect.READ_ONLY, tool_name="kylin.get_panshi_mode")
        result.summary = "Collected mm-cli status."
        result.evidence_tags = ["kylin"]
        return result

    async def _kylin_get_maintenance_mode(self, _: EmptyArgs) -> ToolResult:
        result = await self.run_shell(["mm-cli-maintenance-status"], "/", 15, True, expected_effect=ExpectedEffect.READ_ONLY, tool_name="kylin.get_maintenance_mode")
        result.summary = "Collected maintenance mode."
        result.evidence_tags = ["kylin"]
        return result

    @staticmethod
    def digest(content: str) -> str:
        return sha256(content.encode("utf-8")).hexdigest()
