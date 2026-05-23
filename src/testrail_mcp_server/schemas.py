from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

ParamType = Literal["int", "str", "bool", "dict", "list"]
Classification = Literal["read", "write", "upload", "destructive"]


@dataclass(frozen=True, slots=True)
class ParamSpec:
    name: str
    type: ParamType
    required: bool = True
    default: Any = None
    description: str = ""


@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    description: str
    classification: Classification
    endpoint: str | None = None
    method: Literal["GET", "POST"] = "GET"
    path_params: tuple[str, ...] = ()
    params: tuple[ParamSpec, ...] = ()
    collection_key: str | None = None
    operation: str = "endpoint"
    upload: bool = False
    destructive: bool = False
    unsupported_reason: str | None = None
    limitations: str = ""

    @property
    def required_inputs(self) -> list[str]:
        return [param.name for param in self.params if param.required]


P_CONFIRM = ParamSpec(
    "confirm", "bool", required=False, default=False, description="Must be true for execution."
)
P_DRY_RUN = ParamSpec(
    "dry_run",
    "bool",
    required=False,
    default=True,
    description="Defaults true; set false for execution.",
)
P_REASON = ParamSpec(
    "reason", "str", required=False, default=None, description="Required for destructive execution."
)
P_PAYLOAD = ParamSpec(
    "payload",
    "dict",
    required=False,
    default=None,
    description="JSON body fields to send to TestRail.",
)
P_PROJECT_OPTIONAL = ParamSpec(
    "project_id",
    "int",
    required=False,
    default=None,
    description="Exact project ID for allowlist enforcement.",
)
P_INCLUDE_RAW = ParamSpec(
    "include_raw",
    "bool",
    required=False,
    default=False,
    description="Return raw TestRail fields after redaction.",
)
P_LIMIT = ParamSpec(
    "limit", "int", required=False, default=None, description="Page size, capped by config."
)
P_OFFSET = ParamSpec("offset", "int", required=False, default=0, description="First offset.")
P_FILTERS = ParamSpec(
    "filters",
    "dict",
    required=False,
    default=None,
    description="Additional TestRail query filters.",
)


def id_param(name: str, description: str | None = None) -> ParamSpec:
    return ParamSpec(name, "int", description=description or f"Exact {name}.")


def str_param(
    name: str, *, required: bool = True, default: str | None = None, description: str = ""
) -> ParamSpec:
    return ParamSpec(name, "str", required=required, default=default, description=description)


def bool_param(
    name: str, *, required: bool = False, default: bool = False, description: str = ""
) -> ParamSpec:
    return ParamSpec(name, "bool", required=required, default=default, description=description)


def list_read(
    name: str,
    endpoint: str,
    path_params: tuple[str, ...],
    collection_key: str,
    description: str,
    extra_params: tuple[ParamSpec, ...] = (),
) -> ToolSpec:
    params = (
        tuple(id_param(param) for param in path_params)
        + extra_params
        + (P_LIMIT, P_OFFSET, P_FILTERS, P_INCLUDE_RAW)
    )
    return ToolSpec(
        name=name,
        description=description,
        classification="read",
        endpoint=endpoint,
        path_params=path_params,
        params=params,
        collection_key=collection_key,
    )


def get_read(name: str, endpoint: str, path_params: tuple[str, ...], description: str) -> ToolSpec:
    return ToolSpec(
        name=name,
        description=description,
        classification="read",
        endpoint=endpoint,
        path_params=path_params,
        params=tuple(id_param(param) for param in path_params) + (P_INCLUDE_RAW,),
    )


def mutation(
    name: str,
    endpoint: str,
    path_params: tuple[str, ...],
    description: str,
    *,
    destructive: bool = False,
    upload: bool = False,
    extra_params: tuple[ParamSpec, ...] = (),
) -> ToolSpec:
    project_gate_param = () if "project_id" in path_params else (P_PROJECT_OPTIONAL,)
    params = (
        tuple(id_param(param) for param in path_params)
        + extra_params
        + project_gate_param
        + (
            P_PAYLOAD,
            P_CONFIRM,
            P_DRY_RUN,
        )
    )
    if destructive:
        params += (P_REASON,)
    return ToolSpec(
        name=name,
        description=description,
        classification="destructive" if destructive else "upload" if upload else "write",
        method="POST",
        endpoint=endpoint,
        path_params=path_params,
        params=params,
        upload=upload,
        destructive=destructive,
    )


def unsupported(name: str, description: str, reason: str) -> ToolSpec:
    return ToolSpec(
        name=name,
        description=description,
        classification="read",
        operation="unsupported",
        unsupported_reason=reason,
        limitations=reason,
    )


def custom(
    name: str,
    description: str,
    classification: Classification,
    *,
    operation: str,
    params: tuple[ParamSpec, ...] = (),
    limitations: str = "",
) -> ToolSpec:
    return ToolSpec(
        name=name,
        description=description,
        classification=classification,
        operation=operation,
        params=params,
        limitations=limitations,
    )
