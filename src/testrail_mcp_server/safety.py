from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import TestRailConfig


@dataclass(frozen=True, slots=True)
class SafetyDecision:
    execute: bool
    response: dict[str, Any]


def check_mutation_gate(
    config: TestRailConfig,
    *,
    tool_name: str,
    endpoint: str,
    target_ids: dict[str, Any],
    project_id: int | None,
    confirm: bool,
    dry_run: bool,
    upload: bool = False,
    destructive: bool = False,
    reason: str | None = None,
    payload: dict[str, Any] | None = None,
) -> SafetyDecision:
    preflight = {
        "tool": tool_name,
        "endpoint": endpoint,
        "target_ids": target_ids,
        "project_id": project_id,
        "classification": "destructive" if destructive else "upload" if upload else "write",
        "dry_run": dry_run,
        "confirm": confirm,
        "payload_keys": sorted((payload or {}).keys()),
        "reason": reason,
    }
    blocked = _blocked_reasons(
        config,
        project_id=project_id,
        confirm=confirm,
        dry_run=dry_run,
        upload=upload,
        destructive=destructive,
        reason=reason,
    )
    if dry_run:
        return SafetyDecision(
            execute=False,
            response={
                "ok": True,
                "executed": False,
                "dry_run": True,
                "preflight": preflight,
                "blocked_reasons": blocked,
            },
        )
    if blocked:
        return SafetyDecision(
            execute=False,
            response={
                "ok": False,
                "executed": False,
                "error": {
                    "type": "safety_gate_blocked",
                    "message": "Safety gates blocked TestRail mutation.",
                    "reasons": blocked,
                },
                "preflight": preflight,
            },
        )
    return SafetyDecision(
        execute=True,
        response={"ok": True, "executed": True, "preflight": preflight},
    )


def _blocked_reasons(
    config: TestRailConfig,
    *,
    project_id: int | None,
    confirm: bool,
    dry_run: bool,
    upload: bool,
    destructive: bool,
    reason: str | None,
) -> list[str]:
    reasons: list[str] = []
    if not config.allow_mutations:
        reasons.append("TESTRAIL_ALLOW_MUTATIONS is not true.")
    if upload and not config.allow_uploads:
        reasons.append("TESTRAIL_ALLOW_UPLOADS is not true.")
    if not confirm:
        reasons.append("Tool call confirm must be true.")
    if dry_run:
        reasons.append("Tool call dry_run must be false for execution.")
    if config.allowed_project_ids:
        if project_id is None:
            reasons.append("project_id is required when TESTRAIL_ALLOWED_PROJECT_IDS is set.")
        elif project_id not in config.allowed_project_ids:
            reasons.append("project_id is not included in TESTRAIL_ALLOWED_PROJECT_IDS.")
    if destructive and not (reason and reason.strip()):
        reasons.append("Destructive tools require a non-empty reason.")
    return reasons


def validate_attachment_path(config: TestRailConfig, path: str | Path) -> dict[str, Any]:
    if config.attachment_root is None:
        return {
            "ok": False,
            "error": {
                "type": "attachment_root_missing",
                "message": "TESTRAIL_ATTACHMENT_ROOT must be set before attachment upload tools can read local files.",
            },
        }
    root = config.attachment_root.resolve()
    candidate = Path(path).expanduser()
    if not candidate.is_absolute():
        candidate = (config.root / candidate).resolve()
    else:
        candidate = candidate.resolve()
    if not candidate.is_file():
        return {
            "ok": False,
            "error": {"type": "attachment_missing", "message": "Attachment path is not a file."},
        }
    try:
        candidate.relative_to(root)
    except ValueError:
        return {
            "ok": False,
            "error": {
                "type": "attachment_path_blocked",
                "message": "Attachment path must be inside TESTRAIL_ATTACHMENT_ROOT.",
            },
        }
    size = candidate.stat().st_size
    if size > config.max_attachment_bytes:
        return {
            "ok": False,
            "error": {
                "type": "attachment_too_large",
                "message": "Attachment exceeds TESTRAIL_MAX_ATTACHMENT_BYTES.",
                "size": size,
                "max_size": config.max_attachment_bytes,
            },
        }
    return {"ok": True, "path": candidate, "size": size}
