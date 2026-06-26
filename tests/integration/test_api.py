from __future__ import annotations

from hashlib import sha256

from fastapi.testclient import TestClient

from kylin_ops_agent.domain import ExecutionEvent, GraphStateData


def _headers() -> dict[str, str]:
    return {"Authorization": "Bearer unit-test-token"}


def test_create_task_and_fetch(app):
    client = TestClient(app)
    response = client.post(
        "/api/tasks",
        json={"user_request": "帮我看看系统磁盘为什么快满了，先排查再处理。"},
        headers=_headers(),
    )
    assert response.status_code == 201
    task = response.json()
    assert task["status"] == "CREATED"
    fetched = client.get(f"/api/tasks/{task['id']}", headers=_headers())
    assert fetched.status_code == 200
    assert fetched.json()["id"] == task["id"]


def test_rag_chunk_endpoint(app, repo):
    client = TestClient(app)
    chunk = repo.list_rag_chunks(limit=1)[0]
    rag_response = client.get(f"/api/rag/chunks/{chunk.chunk_id}", headers=_headers())
    assert rag_response.status_code == 200
    assert rag_response.json()["chunk_id"] == chunk.chunk_id


def test_mcp_tools_expose_only_readonly_contracts(app):
    client = TestClient(app)

    response = client.get("/api/mcp/tools", headers=_headers())

    assert response.status_code == 200
    tools = response.json()["tools"]
    assert tools
    assert all(tool["effect"] == "read_only" for tool in tools)
    assert all(tool["name"] != "file.delete" for tool in tools)


def test_api_rejects_missing_token(app):
    client = TestClient(app)
    response = client.get("/api/tasks")
    assert response.status_code == 401


def test_artifacts_are_scoped_to_task(app, repo):
    client = TestClient(app)
    first_task_id = "task_api_first"
    second_task_id = "task_api_second"
    for task_id in [first_task_id, second_task_id]:
        repo.create_task(
            task_id=task_id,
            user_request=f"task {task_id}",
            normalized_goal="验证 artifact 隔离",
            scenario="test",
            host_context={},
            graph_state=GraphStateData(
                task_id=task_id,
                user_request=f"task {task_id}",
                normalized_goal="验证 artifact 隔离",
                scenario="test",
            ),
        )

    event = ExecutionEvent(
        task_id=first_task_id,
        action_id="act_api_first",
        phase="investigate",
        status="COMPLETED",
        command=["/usr/bin/true"],
        summary="artifact owner task",
    )
    stdout_hash = sha256(b"stdout").hexdigest()
    stderr_hash = sha256(b"stderr").hexdigest()
    event.stdout_ref = repo.save_blob(first_task_id, event.event_id, "stdout", "stdout", stdout_hash)
    event.stderr_ref = repo.save_blob(first_task_id, event.event_id, "stderr", "stderr", stderr_hash)
    event.stdout_hash = stdout_hash
    event.stderr_hash = stderr_hash
    repo.save_execution_event(event)

    leaked = client.get(f"/api/tasks/{second_task_id}/artifacts/{event.event_id}", headers=_headers())
    assert leaked.status_code == 404
