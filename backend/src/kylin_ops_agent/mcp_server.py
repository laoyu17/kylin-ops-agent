from __future__ import annotations

import inspect
import json
import tomllib
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as package_version
from pathlib import Path
from typing import Any

from pydantic.fields import PydanticUndefined
from mcp.server.fastmcp import FastMCP

from .config import Settings, get_settings
from .rag import ensure_rag_index
from .storage import Repository
from .tools import ToolRunner, ToolSpec


READ_ONLY_EFFECT = "read_only"
PACKAGE_NAME = "kylin-ops-agent-backend"


def _application_version() -> str:
    try:
        return package_version(PACKAGE_NAME)
    except PackageNotFoundError:
        pyproject_path = Path(__file__).resolve().parents[2] / "pyproject.toml"
        with pyproject_path.open("rb") as handle:
            data = tomllib.load(handle)
        return str(data["project"]["version"])


def _readonly_tool_contracts(tool_runner: ToolRunner) -> list[dict[str, Any]]:
    return tool_runner.list_readonly_tool_contracts()


def _build_tool_signature(spec: ToolSpec) -> inspect.Signature:
    parameters: list[inspect.Parameter] = []
    for field_name, field in spec.args_model.model_fields.items():
        default = field.default
        if default is PydanticUndefined:
            default = inspect.Parameter.empty
        parameters.append(
            inspect.Parameter(
                field_name,
                kind=inspect.Parameter.KEYWORD_ONLY,
                default=default,
                annotation=field.annotation,
            )
        )
    return inspect.Signature(parameters=parameters, return_annotation=str)


def _make_tool_handler(tool_runner: ToolRunner, spec: ToolSpec):
    async def _tool_handler(**kwargs: Any) -> str:
        result = await tool_runner.execute_tool(spec.name, kwargs)
        payload = {
            "summary": result.summary,
            "redacted_excerpt": result.redacted_excerpt,
            "structured_output_json": result.structured_output_json,
            "evidence_tags": result.evidence_tags,
            "exit_code": result.exit_code,
        }
        return json.dumps(payload, ensure_ascii=False)

    _tool_handler.__name__ = spec.name.replace(".", "_").replace("-", "_")
    _tool_handler.__doc__ = spec.description
    _tool_handler.__signature__ = _build_tool_signature(spec)
    _tool_handler.__annotations__ = {
        field_name: field.annotation
        for field_name, field in spec.args_model.model_fields.items()
    }
    _tool_handler.__annotations__["return"] = str
    return _tool_handler


def build_mcp_server(
    *,
    settings: Settings | None = None,
    repository: Repository | None = None,
    tool_runner: ToolRunner | None = None,
) -> FastMCP:
    settings = settings or get_settings()
    repository = repository or Repository(settings)
    repository.init_db()
    ensure_rag_index(repository, settings)
    tool_runner = tool_runner or ToolRunner(settings, repository=repository)
    mcp = FastMCP("kylin-ops-agent")
    # FastMCP 1.12 does not expose a public version argument; the low-level
    # server uses this field for initialize.serverInfo.version.
    mcp._mcp_server.version = _application_version()  # noqa: SLF001

    for contract in _readonly_tool_contracts(tool_runner):
        spec = tool_runner.get_tool_spec(contract["name"])
        mcp.tool(
            name=spec.name,
            description=contract["description"],
        )(_make_tool_handler(tool_runner, spec))

    return mcp


def main() -> None:
    build_mcp_server().run()
