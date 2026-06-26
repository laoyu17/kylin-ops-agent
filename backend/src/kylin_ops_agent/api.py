from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from .config import Settings
from .domain import ApprovalSubmission, RagChunk, TaskDetail, TaskSummary
from .orchestrator import Orchestrator
from .storage import Repository
from .tools import ToolRunner


class CreateTaskRequest(BaseModel):
    user_request: str


class ApprovalRequest(BaseModel):
    actor: str = "operator"
    approved: bool
    comment: str | None = None


def _require_bearer_token(settings: Settings):
    async def dependency(
        authorization: str | None = Header(default=None),
        access_token: str | None = Query(default=None),
    ) -> None:
        expected = f"Bearer {settings.api_auth_token}"
        if authorization == expected or access_token == settings.api_auth_token:
            return
        if authorization != expected:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized")

    return dependency


def build_router(
    repo: Repository,
    orchestrator: Orchestrator,
    tool_runner: ToolRunner,
    poll_interval: float,
    settings: Settings,
) -> APIRouter:
    router = APIRouter(prefix="/api")
    require_auth = _require_bearer_token(settings)

    @router.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @router.get("/tools")
    async def list_tools(_: None = Depends(require_auth)) -> list[dict[str, object]]:
        return tool_runner.list_tool_contracts()

    @router.get("/mcp/tools")
    async def list_mcp_tools(_: None = Depends(require_auth)) -> dict[str, object]:
        return {"tools": tool_runner.list_readonly_tool_contracts()}

    @router.get("/tasks", response_model=list[TaskSummary])
    async def list_tasks(_: None = Depends(require_auth)) -> list[TaskSummary]:
        return repo.list_tasks()

    @router.post("/tasks", response_model=TaskDetail, status_code=201)
    async def create_task(request: CreateTaskRequest, _: None = Depends(require_auth)) -> TaskDetail:
        task_id = await orchestrator.submit_task(request.user_request)
        return repo.get_task_detail(task_id)

    @router.get("/tasks/{task_id}", response_model=TaskDetail)
    async def get_task(task_id: str, _: None = Depends(require_auth)) -> TaskDetail:
        try:
            return repo.get_task_detail(task_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="task not found") from exc

    @router.get("/tasks/{task_id}/events")
    async def get_task_events(task_id: str, _: None = Depends(require_auth)) -> list[dict[str, object]]:
        try:
            return [event.model_dump(mode="json") for event in repo.task_timeline(task_id)]
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="task not found") from exc

    @router.post("/tasks/{task_id}/approval", response_model=TaskDetail)
    async def approve_task(task_id: str, request: ApprovalRequest, _: None = Depends(require_auth)) -> TaskDetail:
        try:
            return await orchestrator.apply_approval(
                task_id,
                ApprovalSubmission(actor=request.actor, approved=request.approved, comment=request.comment),
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="task not found") from exc
        except PermissionError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @router.get("/tasks/{task_id}/artifacts/{event_id}")
    async def get_artifacts(task_id: str, event_id: str, _: None = Depends(require_auth)) -> dict[str, object]:
        try:
            repo.get_task_detail(task_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="task not found") from exc
        blobs = repo.get_blobs_by_event(task_id, event_id)
        if not blobs:
            raise HTTPException(status_code=404, detail="artifacts not found")
        return blobs

    @router.get("/rag/chunks/{chunk_id}", response_model=RagChunk)
    async def get_rag_chunk(chunk_id: str, _: None = Depends(require_auth)) -> RagChunk:
        chunk = repo.open_rag_chunk(chunk_id)
        if chunk is None:
            raise HTTPException(status_code=404, detail="rag chunk not found")
        return chunk

    @router.get("/tasks/{task_id}/stream")
    async def stream_task(task_id: str, _: None = Depends(require_auth)) -> StreamingResponse:
        try:
            repo.get_task_detail(task_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="task not found") from exc

        async def event_stream() -> AsyncIterator[str]:
            last_payload: str | None = None
            while True:
                detail = repo.get_task_detail(task_id)
                payload = json.dumps(detail.model_dump(mode="json"), ensure_ascii=False)
                if payload != last_payload:
                    yield f"event: task\ndata: {payload}\n\n"
                    last_payload = payload
                if detail.status.value in {"COMPLETED", "BLOCKED", "FAILED"}:
                    break
                await asyncio.sleep(poll_interval)

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    return router
