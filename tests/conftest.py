from __future__ import annotations

from pathlib import Path

import pytest

from kylin_ops_agent.config import Settings
from kylin_ops_agent.llm import build_llm_provider
from kylin_ops_agent.main import create_app
from kylin_ops_agent.orchestrator import Orchestrator
from kylin_ops_agent.storage import Repository
from kylin_ops_agent.tools import ToolRunner


@pytest.fixture()
def settings(tmp_path: Path) -> Settings:
    project_root = Path(__file__).resolve().parents[1]
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'app.db'}",
        artifact_size_limit=4000,
        event_poll_interval_sec=0.01,
        api_auth_token="unit-test-token",
        deepseek_api_key="unit-test-deepseek-key",
        report_host_id="test-host",
        app_root=str(project_root),
        release_root=str(project_root / "releases"),
        runtime_data_dir=str(tmp_path),
        runtime_log_dir=str(tmp_path / "logs"),
        frontend_dist_dir=str(project_root / "frontend" / "dist"),
        sudo_wrapper_path=str(project_root / "ops" / "bin" / "kylin-agent-sudo-wrapper"),
        sudo_wrapper_allowlist_path=str(project_root / "ops" / "sudo-wrapper-allowlist.toml"),
        rag_source_paths=[
            str(project_root / "比赛要求.md"),
            str(project_root / "设计方案.md.txt"),
            str(project_root / "DeepSeekAPI使用.md"),
            str(project_root / "麒麟官方文档"),
        ],
    )


@pytest.fixture()
def repo(settings: Settings) -> Repository:
    repository = Repository(settings)
    repository.init_db()
    return repository


@pytest.fixture()
def tool_runner(settings: Settings, repo: Repository) -> ToolRunner:
    return ToolRunner(settings, repository=repo)


@pytest.fixture()
def orchestrator(settings: Settings, repo: Repository, tool_runner: ToolRunner) -> Orchestrator:
    return Orchestrator(settings, repo, tool_runner, build_llm_provider(settings))


@pytest.fixture()
def app(settings: Settings, repo: Repository, tool_runner: ToolRunner):
    return create_app(settings, tool_runner=tool_runner, repository=repo)
