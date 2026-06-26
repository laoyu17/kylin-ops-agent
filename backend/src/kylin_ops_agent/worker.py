from __future__ import annotations

import asyncio

from .config import get_settings
from .llm import build_llm_provider
from .domain import TaskStatus
from .orchestrator import Orchestrator
from .rag import ensure_rag_index
from .storage import Repository
from .tools import ToolRunner


async def run_worker() -> None:
    settings = get_settings()
    settings.validate_runtime_requirements()
    repository = Repository(settings)
    repository.init_db()
    ensure_rag_index(repository, settings)
    orchestrator = Orchestrator(
        settings,
        repository,
        ToolRunner(settings, repository=repository),
        build_llm_provider(settings),
    )
    eligible_statuses = [
        TaskStatus.CREATED,
        TaskStatus.PLANNED,
        TaskStatus.REVIEWED,
        TaskStatus.WAITING_APPROVAL,
        TaskStatus.EXECUTED,
        TaskStatus.REPORTING,
    ]
    while True:
        task = repository.claim_next_task(settings.worker_id, eligible_statuses=eligible_statuses)
        if task is None:
            await asyncio.sleep(1.0)
            continue
        try:
            if task.status == TaskStatus.WAITING_APPROVAL and repository.latest_approval(task.id) is None:
                repository.release_task_claim(task.id, settings.worker_id)
                await asyncio.sleep(0.2)
                continue
            await orchestrator.process_task(task.id)
        finally:
            repository.release_task_claim(task.id, settings.worker_id)


def main() -> None:
    asyncio.run(run_worker())
