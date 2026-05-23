from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, list_read, mutation, str_param, unsupported

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_attachments_for_case",
        "get_attachments_for_case/{case_id}",
        ("case_id",),
        "attachments",
        "List attachments for a case if supported by the TestRail version.",
    ),
    list_read(
        "testrail_list_attachments_for_run",
        "get_attachments_for_run/{run_id}",
        ("run_id",),
        "attachments",
        "List attachments for a run if supported by the TestRail version.",
    ),
    list_read(
        "testrail_list_attachments_for_result",
        "get_attachments_for_result/{result_id}",
        ("result_id",),
        "attachments",
        "List attachments for a result if supported by the TestRail version.",
    ),
    unsupported(
        "testrail_get_attachment_metadata",
        "Get attachment metadata if supported.",
        "TestRail documents attachment download/list endpoints, but no stable metadata-only endpoint was verified.",
    ),
    ToolSpec(
        name="testrail_download_attachment",
        description="Download a TestRail attachment and return bounded base64 content.",
        classification="read",
        endpoint="get_attachment/{attachment_id}",
        path_params=("attachment_id",),
        params=(str_param("attachment_id"),),
        operation="download_attachment",
        limitations="Returns base64 only when the response size is within TESTRAIL_MAX_ATTACHMENT_BYTES.",
    ),
    mutation(
        "testrail_add_attachment_to_case",
        "add_attachment_to_case/{case_id}",
        ("case_id",),
        "Upload an attachment to a case.",
        upload=True,
        extra_params=(str_param("file_path"),),
    ),
    mutation(
        "testrail_add_attachment_to_run",
        "add_attachment_to_run/{run_id}",
        ("run_id",),
        "Upload an attachment to a run.",
        upload=True,
        extra_params=(str_param("file_path"),),
    ),
    mutation(
        "testrail_add_attachment_to_result",
        "add_attachment_to_result/{result_id}",
        ("result_id",),
        "Upload an attachment to a result.",
        upload=True,
        extra_params=(str_param("file_path"),),
    ),
    mutation(
        "testrail_delete_attachment",
        "delete_attachment/{attachment_id}",
        ("attachment_id",),
        "Delete an attachment.",
        destructive=True,
    ),
]
