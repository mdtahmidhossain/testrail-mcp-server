from __future__ import annotations

from pathlib import Path

import pytest

from testrail_mcp_server.config import TestRailConfig, load_config

DEFAULT_ENV = """\
TESTRAIL_URL=https://example.testrail.io
TESTRAIL_USERNAME=user@example.com
TESTRAIL_API_KEY=secret-api-key
TESTRAIL_TLS_VERIFY=true
TESTRAIL_TIMEOUT_SECONDS=30
TESTRAIL_PAGE_LIMIT=2
TESTRAIL_MAX_PAGES=2
TESTRAIL_ALLOW_MUTATIONS=false
TESTRAIL_ALLOW_UPLOADS=false
TESTRAIL_ALLOWED_PROJECT_IDS=
TESTRAIL_ATTACHMENT_ROOT=
TESTRAIL_MAX_ATTACHMENT_BYTES=100
"""


def write_env(root: Path, content: str = DEFAULT_ENV) -> Path:
    path = root / ".env"
    path.write_text(content, encoding="utf-8")
    return path


@pytest.fixture
def config_root(tmp_path: Path) -> Path:
    write_env(tmp_path)
    return tmp_path


@pytest.fixture
def config(config_root: Path) -> TestRailConfig:
    return load_config(config_root)
