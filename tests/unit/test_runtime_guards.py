from __future__ import annotations

from pathlib import Path

import pytest

from kylin_ops_agent.config import Settings
from kylin_ops_agent.llm import DeepSeekProvider, build_llm_provider
from kylin_ops_agent.main import create_app


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _repo_backed_settings(tmp_path: Path, **overrides: object) -> Settings:
    project_root = _project_root()
    payload = {
        "database_url": f"sqlite:///{tmp_path / 'app.db'}",
        "api_auth_token": "unit-test-token",
        "deepseek_api_key": "unit-test-deepseek-key",
        "app_root": str(project_root),
        "release_root": str(project_root / "releases"),
        "runtime_data_dir": str(tmp_path),
        "runtime_log_dir": str(tmp_path / "logs"),
        "sudo_wrapper_path": str(project_root / "ops" / "bin" / "kylin-agent-sudo-wrapper"),
        "sudo_wrapper_allowlist_path": str(project_root / "ops" / "sudo-wrapper-allowlist.toml"),
        "rag_source_paths": [
            str(project_root / "比赛要求.md"),
            str(project_root / "设计方案.md.txt"),
            str(project_root / "DeepSeekAPI使用.md"),
            str(project_root / "麒麟官方文档"),
        ],
    }
    payload.update(overrides)
    return Settings(**payload)


def test_build_llm_provider_returns_real_provider(settings):
    provider = build_llm_provider(settings)
    assert isinstance(provider, DeepSeekProvider)


def test_create_app_rejects_placeholder_runtime_config(tmp_path: Path):
    settings = _repo_backed_settings(tmp_path, api_auth_token="-".join(["change", "me"]))
    with pytest.raises(RuntimeError, match="KYLIN_AGENT_API_AUTH_TOKEN"):
        create_app(settings=settings)


def test_repo_contains_no_runtime_shortcuts():
    root = _project_root()
    disallowed = [
        " ".join(["class", "".join(["Fixture", "LLM", "Provider"])]),
        "_".join(["tool", "mode"]),
        "_".join(["run", "tasks", "in", "process"]),
        " ".join(["fixture", "result"]),
        " ".join(["Fixture", "audit", "trace"]),
        " ".join(["Fixture", "rag", "search"]),
        " ".join(["Fixture", "rag", "open"]),
    ]
    scoped_files = [
        *root.joinpath("backend", "src").rglob("*.py"),
        *root.joinpath("frontend", "src").rglob("*.js"),
        *root.joinpath("tests").rglob("*.py"),
    ]
    skipped = {Path(__file__).resolve()}
    for path in scoped_files:
        if "node_modules" in path.parts or "__pycache__" in path.parts or path in skipped:
            continue
        content = path.read_text(encoding="utf-8", errors="replace")
        for marker in disallowed:
            assert marker not in content, f"disallowed runtime shortcut marker {marker!r} found in {path}"

    docs = [
        root / "设计方案.md.txt",
        root / "backend" / "README.md",
    ]
    for path in docs:
        content = path.read_text(encoding="utf-8", errors="replace").lower()
        assert "fixture provider" not in content, f"legacy fixture documentation found in {path}"
