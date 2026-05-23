from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from dotenv import dotenv_values

from .errors import ConfigError


@dataclass(frozen=True, slots=True)
class TestRailConfig:
    root: Path
    url: str
    username: str
    secret: str
    secret_source: str
    tls_verify: bool = True
    timeout_seconds: float = 30.0
    page_limit: int = 250
    max_pages: int = 20
    allow_mutations: bool = False
    allow_uploads: bool = False
    allowed_project_ids: frozenset[int] = frozenset()
    attachment_root: Path | None = None
    max_attachment_bytes: int = 10_485_760

    @property
    def warnings(self) -> list[str]:
        warnings: list[str] = []
        if not self.tls_verify:
            warnings.append("TESTRAIL_TLS_VERIFY=false disables TLS certificate verification.")
        if self.allow_mutations:
            warnings.append(
                "TESTRAIL_ALLOW_MUTATIONS=true enables write tools when call gates pass."
            )
        if self.allow_uploads:
            warnings.append(
                "TESTRAIL_ALLOW_UPLOADS=true enables result/attachment upload tools when call gates pass."
            )
        return warnings

    @property
    def secrets(self) -> tuple[str, ...]:
        return (self.secret,)


def load_config(root: Path | None = None) -> TestRailConfig:
    server_root = (root or Path.cwd()).resolve()
    env_path = server_root / ".env"
    if not env_path.is_file():
        raise ConfigError(f"Missing TestRail configuration file: {env_path}")

    values = {key: value for key, value in dotenv_values(env_path).items() if value is not None}

    url = _first(values, "TESTRAIL_URL", "TESTRAIL_BASE_URL")
    username = _first(values, "TESTRAIL_USERNAME", "TESTRAIL_USER", "TESTRAIL_EMAIL")
    secret, secret_source = _secret(values)

    if not url:
        raise ConfigError("Missing TESTRAIL_URL or TESTRAIL_BASE_URL in server-root .env.")
    if not username:
        raise ConfigError(
            "Missing TESTRAIL_USERNAME, TESTRAIL_USER, or TESTRAIL_EMAIL in server-root .env."
        )
    if not secret:
        raise ConfigError(
            "Missing TESTRAIL_API_KEY/TESTRAIL_TOKEN, or TESTRAIL_PASSWORD fallback, in server-root .env."
        )

    normalized_url = _normalize_url(url)
    attachment_root = _optional_path(server_root, values.get("TESTRAIL_ATTACHMENT_ROOT"))

    return TestRailConfig(
        root=server_root,
        url=normalized_url,
        username=username.strip(),
        secret=secret,
        secret_source=secret_source,
        tls_verify=_parse_bool(values.get("TESTRAIL_TLS_VERIFY"), default=True),
        timeout_seconds=_parse_float(
            values.get("TESTRAIL_TIMEOUT_SECONDS"), "TESTRAIL_TIMEOUT_SECONDS", 30.0
        ),
        page_limit=_parse_int(
            values.get("TESTRAIL_PAGE_LIMIT"), "TESTRAIL_PAGE_LIMIT", 250, minimum=1, maximum=250
        ),
        max_pages=_parse_int(values.get("TESTRAIL_MAX_PAGES"), "TESTRAIL_MAX_PAGES", 20, minimum=1),
        allow_mutations=_parse_bool(values.get("TESTRAIL_ALLOW_MUTATIONS"), default=False),
        allow_uploads=_parse_bool(values.get("TESTRAIL_ALLOW_UPLOADS"), default=False),
        allowed_project_ids=_parse_id_set(values.get("TESTRAIL_ALLOWED_PROJECT_IDS")),
        attachment_root=attachment_root,
        max_attachment_bytes=_parse_int(
            values.get("TESTRAIL_MAX_ATTACHMENT_BYTES"),
            "TESTRAIL_MAX_ATTACHMENT_BYTES",
            10_485_760,
            minimum=1,
        ),
    )


def _first(values: dict[str, str], *names: str) -> str | None:
    for name in names:
        value = values.get(name)
        if value and value.strip():
            return value.strip()
    return None


def _secret(values: dict[str, str]) -> tuple[str | None, str]:
    for name in ("TESTRAIL_API_KEY", "TESTRAIL_TOKEN"):
        value = values.get(name)
        if value and value.strip():
            return value.strip(), name
    password = values.get("TESTRAIL_PASSWORD")
    if password and password.strip():
        return password.strip(), "TESTRAIL_PASSWORD"
    return None, ""


def _normalize_url(raw_url: str) -> str:
    value = raw_url.strip().rstrip("/")
    parsed = urlparse(value)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
        raise ConfigError(
            "TESTRAIL_URL must be an absolute http(s) URL such as https://example.testrail.io."
        )
    return value


def _parse_bool(value: str | None, *, default: bool) -> bool:
    if value is None or not value.strip():
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "y", "on"}:
        return True
    if normalized in {"0", "false", "no", "n", "off"}:
        return False
    raise ConfigError(f"Invalid boolean value: {value!r}")


def _parse_int(
    value: str | None,
    name: str,
    default: int,
    *,
    minimum: int,
    maximum: int | None = None,
) -> int:
    if value is None or not value.strip():
        return default
    try:
        parsed = int(value.strip())
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer.") from exc
    if parsed < minimum:
        raise ConfigError(f"{name} must be at least {minimum}.")
    if maximum is not None and parsed > maximum:
        raise ConfigError(f"{name} must be at most {maximum}.")
    return parsed


def _parse_float(value: str | None, name: str, default: float) -> float:
    if value is None or not value.strip():
        return default
    try:
        parsed = float(value.strip())
    except ValueError as exc:
        raise ConfigError(f"{name} must be a number.") from exc
    if parsed <= 0:
        raise ConfigError(f"{name} must be greater than 0.")
    return parsed


def _parse_id_set(value: str | None) -> frozenset[int]:
    if value is None or not value.strip():
        return frozenset()
    ids: set[int] = set()
    for item in value.split(","):
        stripped = item.strip()
        if not stripped:
            continue
        try:
            ids.add(int(stripped))
        except ValueError as exc:
            raise ConfigError(
                "TESTRAIL_ALLOWED_PROJECT_IDS must be a comma-separated list of integer IDs."
            ) from exc
    return frozenset(ids)


def _optional_path(root: Path, value: str | None) -> Path | None:
    if value is None or not value.strip():
        return None
    path = Path(value.strip()).expanduser()
    if not path.is_absolute():
        path = root / path
    return path.resolve()
