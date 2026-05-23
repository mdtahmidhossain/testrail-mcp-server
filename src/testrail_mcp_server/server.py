from __future__ import annotations

import inspect
import json
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast
from urllib.parse import urlparse
from xml.etree import ElementTree

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from .client import TestRailClient
from .config import TestRailConfig, load_config
from .errors import ConfigError, TestRailAPIError
from .pagination import paginate
from .redact import redact_text
from .safety import check_mutation_gate, validate_attachment_path
from .schemas import ToolSpec
from .serialize import compact_item
from .tools import all_specs

TYPE_MAP: dict[str, type[Any]] = {
    "int": int,
    "str": str,
    "bool": bool,
    "dict": dict,
    "list": list,
}


def create_mcp(
    config: TestRailConfig | None = None,
    *,
    client_factory: Callable[[TestRailConfig], TestRailClient] = TestRailClient,
) -> FastMCP:
    cfg = config or load_config()
    specs = all_specs()
    mcp = FastMCP("testrail-mcp-server")

    for spec in specs:
        mcp.tool(name=spec.name, description=spec.description)(
            _build_tool_function(spec, cfg, client_factory, specs)
        )

    @mcp.resource("testrail://projects")
    def projects_resource() -> dict[str, Any]:
        spec = _spec_by_name(specs, "testrail_list_projects")
        return execute_tool(spec, {}, cfg, client_factory, specs)

    @mcp.resource("testrail://project/{project_id}")
    def project_resource(project_id: int) -> dict[str, Any]:
        spec = _spec_by_name(specs, "testrail_get_project")
        return execute_tool(spec, {"project_id": project_id}, cfg, client_factory, specs)

    @mcp.resource("testrail://case/{case_id}")
    def case_resource(case_id: int) -> dict[str, Any]:
        spec = _spec_by_name(specs, "testrail_get_case")
        return execute_tool(spec, {"case_id": case_id}, cfg, client_factory, specs)

    @mcp.resource("testrail://run/{run_id}")
    def run_resource(run_id: int) -> dict[str, Any]:
        spec = _spec_by_name(specs, "testrail_get_run")
        return execute_tool(spec, {"run_id": run_id}, cfg, client_factory, specs)

    @mcp.resource("testrail://plan/{plan_id}")
    def plan_resource(plan_id: int) -> dict[str, Any]:
        spec = _spec_by_name(specs, "testrail_get_plan")
        return execute_tool(spec, {"plan_id": plan_id}, cfg, client_factory, specs)

    @mcp.prompt()
    def testrail_summarize_project_status(project_id: int) -> str:
        return (
            f"Summarize TestRail project {project_id}. Use read-only tools first: project, "
            "milestones, active runs, plans, statuses, and recent failed results. Do not mutate."
        )

    @mcp.prompt()
    def testrail_triage_failed_run(run_id: int) -> str:
        return (
            f"Triage failed tests in TestRail run {run_id}. Fetch run metadata, tests filtered by "
            "failed/retest status, and recent results. Summarize likely owners and next actions."
        )

    @mcp.prompt()
    def testrail_prepare_result_upload(run_id: int) -> str:
        return (
            f"Prepare a safe result upload for run {run_id}. Validate report shape, preview TRCLI "
            "or API payloads, and require TESTRAIL_ALLOW_UPLOADS, TESTRAIL_ALLOW_MUTATIONS, "
            "confirm=true, and dry_run=false before any upload."
        )

    @mcp.prompt()
    def testrail_review_case_quality(project_id: int) -> str:
        return (
            f"Review TestRail case quality in project {project_id}. Inspect cases read-only, look "
            "for missing priority/type/steps/references, and propose updates without writing."
        )

    @mcp.prompt()
    def testrail_plan_safe_mutation(tool_name: str, target_id: int) -> str:
        return (
            f"Plan a safe TestRail mutation using {tool_name} on exact target ID {target_id}. "
            "First fetch current state, explain impact, use dry_run=true, then require explicit "
            "confirm=true and dry_run=false only after operator approval."
        )

    return mcp


def execute_tool(
    spec: ToolSpec,
    args: dict[str, Any],
    config: TestRailConfig | None = None,
    client_factory: Callable[[TestRailConfig], TestRailClient] = TestRailClient,
    specs: list[ToolSpec] | None = None,
) -> dict[str, Any]:
    cfg = config or load_config()
    all_tool_specs = specs or all_specs()
    clean_args = _with_defaults(spec, args)
    try:
        if spec.operation == "unsupported":
            return _unsupported_response(spec)
        if spec.operation != "endpoint":
            return _execute_custom(spec, clean_args, cfg, client_factory, all_tool_specs)
        return _execute_endpoint(spec, clean_args, cfg, client_factory)
    except ConfigError as exc:
        raise ToolError(str(exc)) from exc
    except TestRailAPIError as exc:
        return exc.as_dict()


def _execute_endpoint(
    spec: ToolSpec,
    args: dict[str, Any],
    config: TestRailConfig,
    client_factory: Callable[[TestRailConfig], TestRailClient],
) -> dict[str, Any]:
    endpoint = _format_endpoint(spec, args)
    target_ids = {name: args[name] for name in spec.path_params if name in args}
    include_raw = bool(args.get("include_raw", False))

    if spec.classification != "read":
        project_id = _coerce_optional_int(args.get("project_id"))
        decision = check_mutation_gate(
            config,
            tool_name=spec.name,
            endpoint=endpoint,
            target_ids=target_ids,
            project_id=project_id,
            confirm=bool(args.get("confirm", False)),
            dry_run=bool(args.get("dry_run", True)),
            upload=spec.upload,
            destructive=spec.destructive,
            reason=args.get("reason"),
            payload=args.get("payload") if isinstance(args.get("payload"), dict) else None,
        )
        if not decision.execute:
            return decision.response

        if spec.method == "GET":
            with client_factory(config) as client:
                data = client.get(endpoint)
            return {
                "ok": True,
                "executed": True,
                "result": compact_item(data, include_raw=include_raw, secrets=config.secrets),
            }

        if spec.upload and "file_path" in args:
            validation = validate_attachment_path(config, str(args["file_path"]))
            if not validation.get("ok"):
                return validation
            with client_factory(config) as client:
                data = client.upload_attachment(endpoint, Path(validation["path"]))
            return {
                "ok": True,
                "executed": True,
                "result": compact_item(data, include_raw=True, secrets=config.secrets),
            }

        with client_factory(config) as client:
            data = client.post(
                endpoint, data=args.get("payload") if isinstance(args.get("payload"), dict) else {}
            )
        return {
            "ok": True,
            "executed": True,
            "result": compact_item(data, include_raw=include_raw, secrets=config.secrets),
        }

    query = _query_params(spec, args, config)
    with client_factory(config) as client:
        if spec.collection_key:
            limit = int(query.pop("limit"))
            offset = int(query.pop("offset"))

            def fetch_page(page_limit: int, page_offset: int) -> Any:
                page_params = dict(query)
                page_params.update({"limit": page_limit, "offset": page_offset})
                return client.get(endpoint, params=page_params)

            page = paginate(
                fetch_page,
                collection_key=spec.collection_key,
                limit=limit,
                offset=offset,
                max_pages=config.max_pages,
                include_raw=include_raw,
                secrets=config.secrets,
            )
            return {"ok": True, "endpoint": endpoint, **page}
        data = client.get(endpoint, params=query)
    return {
        "ok": True,
        "endpoint": endpoint,
        "result": compact_item(data, include_raw=include_raw, secrets=config.secrets),
    }


def _execute_custom(
    spec: ToolSpec,
    args: dict[str, Any],
    config: TestRailConfig,
    client_factory: Callable[[TestRailConfig], TestRailClient],
    specs: list[ToolSpec],
) -> dict[str, Any]:
    if spec.operation == "ping":
        with client_factory(config) as client:
            client.get("get_projects", params={"limit": 1, "offset": 0})
        return {"ok": True, "message": "Connected to TestRail API with configured credentials."}
    if spec.operation == "connection_status":
        return {
            "ok": True,
            "url": config.url,
            "username": _redact_email(config.username),
            "auth": "api_key" if config.secret_source != "TESTRAIL_PASSWORD" else "password",
            "tls_verify": config.tls_verify,
            "warnings": config.warnings,
            "allow_mutations": config.allow_mutations,
            "allow_uploads": config.allow_uploads,
            "allowed_project_ids": sorted(config.allowed_project_ids),
            "attachment_root_configured": config.attachment_root is not None,
        }
    if spec.operation == "instance_info":
        parsed = urlparse(config.url)
        return {
            "ok": True,
            "host": parsed.netloc,
            "scheme": parsed.scheme,
            "api_base": f"{config.url}/index.php?/api/v2/",
            "tls_verify": config.tls_verify,
            "warnings": config.warnings,
        }
    if spec.operation == "api_capabilities":
        include_tools = bool(args.get("include_tools", True))
        return {
            "ok": True,
            "tool_count": len(specs),
            "unsupported_count": len([item for item in specs if item.unsupported_reason]),
            "tools": [_capability(item) for item in specs] if include_tools else None,
        }
    if spec.operation == "search_projects":
        return _search_projects(spec, args, config, client_factory)
    if spec.operation == "search_cases":
        return _search_cases(spec, args, config, client_factory)
    if spec.operation == "find_user_by_email":
        return _find_user_by_email(spec, args, config, client_factory)
    if spec.operation == "download_attachment":
        endpoint = _format_endpoint(spec, args)
        with client_factory(config) as client:
            data = client.download_attachment(endpoint, max_bytes=config.max_attachment_bytes)
        return data
    if spec.operation.startswith("trcli_"):
        return _execute_trcli(spec, args, config)
    return _unsupported_response(spec)


def _search_projects(
    spec: ToolSpec,
    args: dict[str, Any],
    config: TestRailConfig,
    client_factory: Callable[[TestRailConfig], TestRailClient],
) -> dict[str, Any]:
    query = str(args["query"]).lower()
    with client_factory(config) as client:
        data = client.get("get_projects", params={"limit": config.page_limit, "offset": 0})
    items = _items_from_response(data, "projects")
    matches = [item for item in items if query in str(item.get("name", "")).lower()]
    return {
        "ok": True,
        "items": [
            compact_item(item, include_raw=False, secrets=config.secrets) for item in matches
        ],
    }


def _search_cases(
    spec: ToolSpec,
    args: dict[str, Any],
    config: TestRailConfig,
    client_factory: Callable[[TestRailConfig], TestRailClient],
) -> dict[str, Any]:
    endpoint = _format_endpoint(spec, args)
    query_text = str(args["query"]).lower()
    base_query = {
        key: args.get(key) for key in ("suite_id", "section_id") if args.get(key) is not None
    }
    with client_factory(config) as client:
        data = paginate(
            lambda limit, offset: client.get(
                endpoint, params={**base_query, "limit": limit, "offset": offset}
            ),
            collection_key="cases",
            limit=config.page_limit,
            offset=0,
            max_pages=config.max_pages,
            include_raw=True,
            secrets=config.secrets,
        )
    matches = [
        item
        for item in data["items"]
        if query_text in str(item.get("title", "")).lower()
        or query_text in str(item.get("refs", "")).lower()
    ]
    return {
        "ok": True,
        "items": [
            compact_item(item, include_raw=False, secrets=config.secrets) for item in matches
        ],
        "pagination": data["pagination"],
    }


def _find_user_by_email(
    spec: ToolSpec,
    args: dict[str, Any],
    config: TestRailConfig,
    client_factory: Callable[[TestRailConfig], TestRailClient],
) -> dict[str, Any]:
    email = str(args["email"]).lower()
    endpoint = "get_users"
    if args.get("project_id") is not None:
        endpoint = f"get_users/{args['project_id']}"
    with client_factory(config) as client:
        data = client.get(endpoint)
    users = _items_from_response(data, "users")
    matches = [user for user in users if str(user.get("email", "")).lower() == email]
    return {
        "ok": True,
        "items": [
            compact_item(user, include_raw=False, secrets=config.secrets) for user in matches
        ],
    }


def _execute_trcli(spec: ToolSpec, args: dict[str, Any], config: TestRailConfig) -> dict[str, Any]:
    if spec.operation == "trcli_detect":
        local_repo = (config.root.parent / "trcli").resolve()
        return {
            "ok": True,
            "executable": shutil.which("trcli"),
            "local_repo": str(local_repo) if local_repo.exists() else None,
            "local_repo_detected": local_repo.exists(),
        }

    if spec.operation == "trcli_validate_report":
        return _validate_report(
            config, args["report_path"], str(args.get("parser") or "parse_junit")
        )

    if spec.operation in {"trcli_preview_upload", "trcli_build_upload_command"}:
        validation = _validate_report(
            config, args["report_path"], str(args.get("parser") or "parse_junit")
        )
        command = _build_trcli_argv(config, args)
        return {
            "ok": validation.get("ok", False),
            "validation": validation,
            "argv": command,
            "executed": False,
            "redacted": True,
        }

    if spec.operation == "trcli_upload_results":
        validation = _validate_report(
            config, args["report_path"], str(args.get("parser") or "parse_junit")
        )
        if not validation.get("ok"):
            return validation
        command = _build_trcli_argv(config, args, redacted=False)
        decision = check_mutation_gate(
            config,
            tool_name=spec.name,
            endpoint="trcli upload",
            target_ids={"report_path": args["report_path"]},
            project_id=_coerce_optional_int(args.get("project_id")),
            confirm=bool(args.get("confirm", False)),
            dry_run=bool(args.get("dry_run", True)),
            upload=True,
            destructive=False,
            payload={"parser": args.get("parser")},
        )
        if not decision.execute:
            decision.response["argv"] = _build_trcli_argv(config, args)
            return decision.response
        completed = subprocess.run(
            command,
            cwd=config.root,
            text=True,
            capture_output=True,
            timeout=max(30, int(config.timeout_seconds * 4)),
            check=False,
        )
        return {
            "ok": completed.returncode == 0,
            "executed": True,
            "returncode": completed.returncode,
            "stdout": redact_text(completed.stdout[-4000:], config.secrets),
            "stderr": redact_text(completed.stderr[-4000:], config.secrets),
        }

    return _unsupported_response(spec)


def _validate_report(config: TestRailConfig, report_path: str, parser: str) -> dict[str, Any]:
    path = Path(report_path).expanduser()
    path = (config.root / path).resolve() if not path.is_absolute() else path.resolve()
    try:
        path.relative_to(config.root)
    except ValueError:
        return {
            "ok": False,
            "error": {
                "type": "report_path_blocked",
                "message": "Report path must be inside the MCP server root.",
            },
        }
    if not path.is_file():
        return {
            "ok": False,
            "error": {"type": "report_missing", "message": "Report path is not a file."},
        }
    size = path.stat().st_size
    if size > max(config.max_attachment_bytes, 25_000_000):
        return {
            "ok": False,
            "error": {
                "type": "report_too_large",
                "message": "Report is too large for preview validation.",
                "size": size,
            },
        }
    try:
        if parser in {"parse_junit", "parse_robot", "parse_openapi"}:
            root = ElementTree.parse(path).getroot()
            return {
                "ok": True,
                "path": str(path),
                "size": size,
                "parser": parser,
                "root_tag": root.tag,
            }
        if parser == "parse_cucumber":
            with path.open("r", encoding="utf-8") as handle:
                parsed = json.load(handle)
            return {
                "ok": True,
                "path": str(path),
                "size": size,
                "parser": parser,
                "json_type": type(parsed).__name__,
            }
    except (OSError, ElementTree.ParseError, json.JSONDecodeError) as exc:
        return {"ok": False, "error": {"type": "report_invalid", "message": str(exc)}}
    return {
        "ok": False,
        "error": {"type": "parser_unsupported", "message": f"Unsupported TRCLI parser: {parser}"},
    }


def _build_trcli_argv(
    config: TestRailConfig, args: dict[str, Any], *, redacted: bool = True
) -> list[str]:
    parser = str(args.get("parser") or "parse_junit")
    argv = [
        "pyenv",
        "exec",
        "trcli",
        "-y",
        "-h",
        "$TESTRAIL_URL" if redacted else config.url,
        "-u",
        "$TESTRAIL_USERNAME" if redacted else config.username,
        "-k",
        "$TESTRAIL_API_KEY" if redacted else config.secret,
    ]
    if args.get("project_id") is not None:
        argv.extend(["--project-id", str(args["project_id"])])
    elif args.get("project_name"):
        argv.extend(["--project", str(args["project_name"])])
    argv.extend([parser, "-f", str(args["report_path"])])
    if args.get("title"):
        argv.extend(["--title", str(args["title"])])
    if args.get("case_matcher"):
        argv.extend(["--case-matcher", str(args["case_matcher"])])
    if parser == "parse_junit" and args.get("special_parser"):
        argv.extend(["--special-parser", str(args["special_parser"])])
    return argv


def _format_endpoint(spec: ToolSpec, args: dict[str, Any]) -> str:
    if (
        spec.name in {"testrail_list_users", "testrail_find_user_by_email"}
        and args.get("project_id") is not None
    ):
        return f"get_users/{args['project_id']}"
    if not spec.endpoint:
        return ""
    return spec.endpoint.format(**{name: args[name] for name in spec.path_params if name in args})


def _query_params(spec: ToolSpec, args: dict[str, Any], config: TestRailConfig) -> dict[str, Any]:
    excluded = set(spec.path_params) | {
        "include_raw",
        "confirm",
        "dry_run",
        "payload",
        "reason",
        "file_path",
        "project_id",
    }
    query: dict[str, Any] = {}
    for param in spec.params:
        if param.name in excluded:
            continue
        value = args.get(param.name)
        if value is not None:
            query[param.name] = value
    filters = args.get("filters")
    if isinstance(filters, dict):
        query.update(filters)
    if spec.collection_key:
        requested_limit = args.get("limit")
        query["limit"] = (
            min(int(requested_limit), config.page_limit) if requested_limit else config.page_limit
        )
        query["offset"] = int(args.get("offset") or 0)
    return query


def _items_from_response(data: Any, key: str) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict) and isinstance(data.get(key), list):
        return [item for item in data[key] if isinstance(item, dict)]
    return []


def _with_defaults(spec: ToolSpec, args: dict[str, Any]) -> dict[str, Any]:
    values = dict(args)
    for param in spec.params:
        if param.name not in values and not param.required:
            values[param.name] = param.default
    return values


def _build_tool_function(
    spec: ToolSpec,
    config: TestRailConfig,
    client_factory: Callable[[TestRailConfig], TestRailClient],
    specs: list[ToolSpec],
) -> Callable[..., dict[str, Any]]:
    def tool_func(**kwargs: Any) -> dict[str, Any]:
        return execute_tool(spec, kwargs, config, client_factory, specs)

    tool_func.__name__ = spec.name
    tool_func.__qualname__ = spec.name
    tool_func.__annotations__ = {param.name: TYPE_MAP[param.type] for param in spec.params}
    tool_func.__annotations__["return"] = dict[str, Any]
    parameters = []
    for param in spec.params:
        default = inspect.Parameter.empty if param.required else param.default
        parameters.append(
            inspect.Parameter(
                param.name,
                inspect.Parameter.KEYWORD_ONLY,
                default=default,
                annotation=TYPE_MAP[param.type],
            )
        )
    tool_func.__signature__ = inspect.Signature(  # type: ignore[attr-defined]
        parameters,
        return_annotation=dict[str, Any],
    )
    return cast(Callable[..., dict[str, Any]], tool_func)


def _spec_by_name(specs: list[ToolSpec], name: str) -> ToolSpec:
    return next(spec for spec in specs if spec.name == name)


def _capability(spec: ToolSpec) -> dict[str, Any]:
    return {
        "name": spec.name,
        "classification": spec.classification,
        "endpoint": spec.endpoint,
        "method": spec.method if spec.endpoint else None,
        "required_inputs": spec.required_inputs,
        "unsupported": spec.unsupported_reason is not None,
        "limitations": spec.limitations or spec.unsupported_reason,
    }


def _unsupported_response(spec: ToolSpec) -> dict[str, Any]:
    return {
        "ok": False,
        "unsupported": True,
        "tool": spec.name,
        "message": spec.unsupported_reason or "This tool is not implemented.",
    }


def _coerce_optional_int(value: Any) -> int | None:
    if value is None:
        return None
    return int(value)


def _redact_email(value: str) -> str:
    if "@" not in value:
        return "[REDACTED]"
    name, domain = value.split("@", 1)
    visible = name[:1] + "***" if name else "***"
    return f"{visible}@{domain}"
