from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import build_router
from .config import Settings, get_settings
from .llm import build_llm_provider
from .orchestrator import Orchestrator
from .rag import ensure_rag_index
from .storage import Repository
from .tools import ToolRunner


def create_app(
    settings: Settings | None = None,
    *,
    tool_runner: ToolRunner | None = None,
    repository: Repository | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    settings.validate_runtime_requirements()
    repository = repository or Repository(settings)
    repository.init_db()
    ensure_rag_index(repository, settings)
    tool_runner = tool_runner or ToolRunner(settings, repository=repository)
    orchestrator = Orchestrator(settings, repository, tool_runner, build_llm_provider(settings))

    app = FastAPI(title=settings.app_name)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.include_router(build_router(repository, orchestrator, tool_runner, settings.event_poll_interval_sec, settings))

    dist_dir = settings.resolved_frontend_dist_dir
    if dist_dir.exists():
        app.mount("/", StaticFiles(directory=dist_dir, html=True), name="frontend")

    return app


def main() -> None:
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "kylin_ops_agent.main:create_app",
        host=settings.api_host,
        port=settings.api_port,
        factory=True,
        reload=False,
    )


if __name__ == "__main__":
    main()
