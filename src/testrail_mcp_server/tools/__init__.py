from __future__ import annotations

from collections.abc import Iterable

from testrail_mcp_server.schemas import ToolSpec

from . import (
    attachments,
    cases,
    connection,
    metadata,
    milestones,
    plans,
    projects,
    reports,
    results,
    runs,
    sections,
    suites,
    tests,
    trcli_bridge,
    users,
)


def all_specs() -> list[ToolSpec]:
    groups: Iterable[list[ToolSpec]] = (
        connection.SPECS,
        projects.SPECS,
        suites.SPECS,
        sections.SPECS,
        cases.SPECS,
        runs.SPECS,
        tests.SPECS,
        results.SPECS,
        plans.SPECS,
        milestones.SPECS,
        users.SPECS,
        metadata.SPECS,
        attachments.SPECS,
        reports.SPECS,
        trcli_bridge.SPECS,
    )
    return [spec for group in groups for spec in group]
