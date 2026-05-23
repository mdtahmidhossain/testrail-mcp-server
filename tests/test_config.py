from __future__ import annotations

import pytest
from conftest import write_env

from testrail_mcp_server.config import load_config
from testrail_mcp_server.errors import ConfigError


def test_loads_env_from_project_root_only(tmp_path):
    parent_env = tmp_path / ".env"
    parent_env.write_text("TESTRAIL_URL=https://bad.example\n", encoding="utf-8")
    server_root = tmp_path / "server"
    server_root.mkdir()
    write_env(server_root)

    config = load_config(server_root)

    assert config.root == server_root.resolve()
    assert config.url == "https://example.testrail.io"


def test_missing_env_error(tmp_path):
    with pytest.raises(ConfigError, match="Missing TestRail configuration file"):
        load_config(tmp_path)


def test_url_username_and_token_aliases(tmp_path):
    write_env(
        tmp_path,
        """\
TESTRAIL_BASE_URL=https://example.testrail.io/
TESTRAIL_EMAIL=alias@example.com
TESTRAIL_TOKEN=token-value
""",
    )

    config = load_config(tmp_path)

    assert config.url == "https://example.testrail.io"
    assert config.username == "alias@example.com"
    assert config.secret == "token-value"
    assert config.secret_source == "TESTRAIL_TOKEN"


def test_api_key_preferred_over_password(tmp_path):
    write_env(
        tmp_path,
        """\
TESTRAIL_URL=https://example.testrail.io
TESTRAIL_USER=user@example.com
TESTRAIL_PASSWORD=password-value
TESTRAIL_API_KEY=key-value
""",
    )

    config = load_config(tmp_path)

    assert config.secret == "key-value"
    assert config.secret_source == "TESTRAIL_API_KEY"


def test_password_fallback_and_tls_warning(tmp_path):
    write_env(
        tmp_path,
        """\
TESTRAIL_URL=https://example.testrail.io
TESTRAIL_USERNAME=user@example.com
TESTRAIL_PASSWORD=password-value
TESTRAIL_TLS_VERIFY=false
""",
    )

    config = load_config(tmp_path)

    assert config.secret == "password-value"
    assert not config.tls_verify
    assert any("TLS" in warning for warning in config.warnings)


def test_invalid_url_shape(tmp_path):
    write_env(
        tmp_path,
        """\
TESTRAIL_URL=example.testrail.io
TESTRAIL_USERNAME=user@example.com
TESTRAIL_API_KEY=key-value
""",
    )

    with pytest.raises(ConfigError, match="absolute http"):
        load_config(tmp_path)
