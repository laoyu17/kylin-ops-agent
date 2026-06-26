from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path
import socket

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict, TomlConfigSettingsSource


def _default_worker_id() -> str:
    return f"{socket.gethostname()}-{os.getpid()}"


PLACEHOLDER_SECRETS = {"change-me", "dev-token-change-me", "replace-me", "replace_me", "your-token-here"}


def _is_placeholder_secret(value: str | None) -> bool:
    if value is None:
        return True
    normalized = value.strip()
    if not normalized:
        return True
    return normalized.lower() in PLACEHOLDER_SECRETS


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="KYLIN_AGENT_", extra="ignore")

    app_name: str = "Kylin Ops Agent"
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    database_url: str | None = None
    command_timeout_sec: int = 30
    artifact_size_limit: int = 20000
    event_poll_interval_sec: float = 0.5
    rag_chunk_size: int = 1200
    rag_chunk_overlap: int = 180
    rag_chunker_version: str = "heading-v1"
    max_graph_cycles: int = 6
    api_auth_token: str | None = None
    allowed_cors_origins: list[str] = Field(default_factory=lambda: ["http://127.0.0.1:5173", "http://localhost:5173"])

    app_root: str = "/opt/kylin-ops-agent/current"
    release_root: str = "/opt/kylin-ops-agent/releases"
    frontend_dist_dir: str | None = None
    rag_source_paths: list[str] = Field(default_factory=list)
    runtime_data_dir: str = "/var/lib/kylin-ops-agent"
    runtime_log_dir: str = "/var/log/kylin-ops-agent"

    worker_id: str = Field(default_factory=_default_worker_id)
    task_lease_sec: int = 60
    task_heartbeat_sec: int = 20
    action_lease_sec: int = 60

    deepseek_api_key: str | None = None
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_trust_env_proxy: bool = False
    agent_a_model: str = "deepseek-v4-flash"
    agent_b_model: str = "deepseek-v4-flash"
    agent_c_model: str = "deepseek-v4-flash"
    thinking_enabled: bool = True
    reasoning_effort_agent_a: str = "high"
    reasoning_effort_agent_b: str = "max"
    reasoning_effort_agent_c: str = "high"

    sudo_wrapper_path: str = "/usr/local/bin/kylin-agent-sudo-wrapper"
    sudo_wrapper_allowlist_path: str = "/etc/kylin-ops-agent/sudo-wrapper-allowlist.toml"
    report_host_id: str = "local-dev-host"
    default_task_cwd: str = "/"
    unsafe_shell_enabled: bool = False
    shell_readonly_allowlist: list[str] = Field(
        default_factory=lambda: [
            "cat",
            "df",
            "du",
            "find",
            "grep",
            "head",
            "journalctl",
            "ls",
            "lsof",
            "ps",
            "sed",
            "ss",
            "stat",
            "systemctl",
            "tail",
            "uname",
            "whoami",
        ]
    )
    shell_reviewed_allowlist: list[str] = Field(
        default_factory=lambda: [
            "cp",
            "file-delete",
            "install",
            "journal-vacuum-days",
            "journalctl",
            "mkdir",
            "mv",
            "systemctl-restart",
        ]
    )

    allowed_rw_roots: list[str] = Field(
        default_factory=lambda: ["/tmp", "/var/tmp", "/opt", "/etc", "/var/lib", "/var/log"]
    )
    memory_type_whitelist: list[str] = Field(
        default_factory=lambda: ["incident_summary", "host_fact", "guardrail"]
    )
    memory_ttl_min_days: int = 1
    memory_ttl_max_days: int = 365

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls,
        init_settings,
        env_settings,
        dotenv_settings,
        file_secret_settings,
    ):
        config_path = Path(os.getenv("KYLIN_AGENT_CONFIG_FILE", "/etc/kylin-ops-agent/config.toml"))
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            TomlConfigSettingsSource(settings_cls, toml_file=config_path),
            file_secret_settings,
        )

    @model_validator(mode="after")
    def populate_explicit_paths(self) -> "Settings":
        if self.frontend_dist_dir is None:
            self.frontend_dist_dir = str(Path(self.app_root) / "frontend" / "dist")
        if not self.rag_source_paths:
            app_root = Path(self.app_root)
            self.rag_source_paths = [
                str(app_root / "比赛要求.md"),
                str(app_root / "设计方案.md.txt"),
                str(app_root / "DeepSeekAPI使用.md"),
                str(app_root / "麒麟官方文档"),
            ]
        return self

    @property
    def db_path(self) -> Path:
        if self.database_url and self.database_url.startswith("sqlite:///"):
            return Path(self.database_url.removeprefix("sqlite:///"))
        return Path(self.runtime_data_dir) / "app.db"

    @property
    def resolved_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        return f"sqlite:///{self.db_path}"

    @property
    def resolved_frontend_dist_dir(self) -> Path:
        return Path(self.frontend_dist_dir or "").expanduser().resolve()

    @property
    def resolved_rag_source_paths(self) -> list[Path]:
        return [Path(path).expanduser().resolve() for path in self.rag_source_paths]

    def validate_runtime_requirements(self) -> None:
        errors: list[str] = []
        if _is_placeholder_secret(self.api_auth_token):
            errors.append("KYLIN_AGENT_API_AUTH_TOKEN must be set to a non-placeholder value.")
        if _is_placeholder_secret(self.deepseek_api_key):
            errors.append("KYLIN_AGENT_DEEPSEEK_API_KEY must be set to a non-placeholder value.")

        wrapper_path = Path(self.sudo_wrapper_path).expanduser().resolve()
        if not wrapper_path.is_file() or not os.access(wrapper_path, os.X_OK):
            errors.append(f"sudo wrapper is missing or not executable: {wrapper_path}")

        allowlist_path = Path(self.sudo_wrapper_allowlist_path).expanduser().resolve()
        if not allowlist_path.is_file():
            errors.append(f"sudo wrapper allowlist is missing: {allowlist_path}")

        missing_sources = [str(path) for path in self.resolved_rag_source_paths if not path.exists()]
        if missing_sources:
            errors.append(f"missing RAG sources: {', '.join(missing_sources)}")

        if errors:
            joined = "\n- ".join(errors)
            raise RuntimeError(f"Invalid runtime configuration:\n- {joined}")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
