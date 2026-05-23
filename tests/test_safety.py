from __future__ import annotations

from conftest import write_env

from testrail_mcp_server.config import load_config
from testrail_mcp_server.safety import check_mutation_gate, validate_attachment_path


def test_write_blocked_without_env_confirm_and_dry_run_false(config):
    decision = check_mutation_gate(
        config,
        tool_name="testrail_update_run",
        endpoint="update_run/1",
        target_ids={"run_id": 1},
        project_id=None,
        confirm=False,
        dry_run=False,
    )

    assert not decision.execute
    assert "TESTRAIL_ALLOW_MUTATIONS is not true." in decision.response["error"]["reasons"]


def test_write_allowed_when_all_gates_pass(tmp_path):
    write_env(
        tmp_path,
        """\
TESTRAIL_URL=https://example.testrail.io
TESTRAIL_USERNAME=user@example.com
TESTRAIL_API_KEY=key-value
TESTRAIL_ALLOW_MUTATIONS=true
TESTRAIL_ALLOWED_PROJECT_IDS=1,2
""",
    )
    config = load_config(tmp_path)

    decision = check_mutation_gate(
        config,
        tool_name="testrail_update_run",
        endpoint="update_run/5",
        target_ids={"run_id": 5},
        project_id=1,
        confirm=True,
        dry_run=False,
    )

    assert decision.execute


def test_upload_requires_upload_gate(tmp_path):
    write_env(
        tmp_path,
        """\
TESTRAIL_URL=https://example.testrail.io
TESTRAIL_USERNAME=user@example.com
TESTRAIL_API_KEY=key-value
TESTRAIL_ALLOW_MUTATIONS=true
TESTRAIL_ALLOW_UPLOADS=false
""",
    )
    config = load_config(tmp_path)

    decision = check_mutation_gate(
        config,
        tool_name="testrail_add_result",
        endpoint="add_result/1",
        target_ids={"test_id": 1},
        project_id=None,
        confirm=True,
        dry_run=False,
        upload=True,
    )

    assert not decision.execute
    assert "TESTRAIL_ALLOW_UPLOADS is not true." in decision.response["error"]["reasons"]


def test_destructive_dry_run_returns_preflight(config):
    decision = check_mutation_gate(
        config,
        tool_name="testrail_delete_run",
        endpoint="delete_run/1",
        target_ids={"run_id": 1},
        project_id=None,
        confirm=False,
        dry_run=True,
        destructive=True,
    )

    assert not decision.execute
    assert decision.response["dry_run"] is True
    assert decision.response["preflight"]["target_ids"] == {"run_id": 1}


def test_attachment_path_blocked_outside_root(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    attachment_root = root / "attachments"
    attachment_root.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("x", encoding="utf-8")
    write_env(
        root,
        f"""\
TESTRAIL_URL=https://example.testrail.io
TESTRAIL_USERNAME=user@example.com
TESTRAIL_API_KEY=key-value
TESTRAIL_ATTACHMENT_ROOT={attachment_root}
TESTRAIL_MAX_ATTACHMENT_BYTES=100
""",
    )
    config = load_config(root)

    result = validate_attachment_path(config, outside)

    assert not result["ok"]
    assert result["error"]["type"] == "attachment_path_blocked"


def test_attachment_size_blocked(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    attachment_root = root / "attachments"
    attachment_root.mkdir()
    big_file = attachment_root / "big.txt"
    big_file.write_text("0123456789", encoding="utf-8")
    write_env(
        root,
        f"""\
TESTRAIL_URL=https://example.testrail.io
TESTRAIL_USERNAME=user@example.com
TESTRAIL_API_KEY=key-value
TESTRAIL_ATTACHMENT_ROOT={attachment_root}
TESTRAIL_MAX_ATTACHMENT_BYTES=3
""",
    )
    config = load_config(root)

    result = validate_attachment_path(config, big_file)

    assert not result["ok"]
    assert result["error"]["type"] == "attachment_too_large"
