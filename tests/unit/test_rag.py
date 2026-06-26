from __future__ import annotations

import threading

from kylin_ops_agent.rag import ensure_rag_index
from kylin_ops_agent.storage import Repository


def test_ensure_rag_index_is_process_safe(settings):
    repositories = [Repository(settings) for _ in range(4)]
    for repository in repositories:
        repository.init_db()

    errors: list[Exception] = []

    def run(repository: Repository) -> None:
        try:
            ensure_rag_index(repository, settings)
        except Exception as exc:  # pragma: no cover - assertion below reports failures
            errors.append(exc)

    threads = [threading.Thread(target=run, args=(repository,)) for repository in repositories]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert not errors

    verifier = Repository(settings)
    manifest = verifier.get_rag_manifest()
    assert manifest is not None
    assert verifier.rag_count() == manifest.chunk_count
