from __future__ import annotations

import base64
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import httpx

from .config import TestRailConfig
from .errors import TestRailAPIError
from .redact import redact_text
from .serialize import json_safe


class TestRailClient:
    def __init__(self, config: TestRailConfig) -> None:
        self.config = config
        self._client = httpx.Client(
            auth=(config.username, config.secret),
            timeout=config.timeout_seconds,
            verify=config.tls_verify,
            headers={"Content-Type": "application/json"},
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> TestRailClient:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def get(self, endpoint: str, params: dict[str, Any] | None = None) -> Any:
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint: str, data: dict[str, Any] | None = None) -> Any:
        return self._request("POST", endpoint, json=data or {})

    def upload_attachment(self, endpoint: str, path: Path) -> Any:
        url = self._url(endpoint)
        try:
            with path.open("rb") as handle:
                response = self._client.post(
                    url,
                    files={"attachment": (path.name, handle, "application/octet-stream")},
                    headers={},
                )
        except httpx.HTTPError as exc:
            raise self._api_error("POST", endpoint, None, str(exc)) from exc
        return self._handle_response("POST", endpoint, response)

    def download_attachment(self, endpoint: str, *, max_bytes: int) -> dict[str, Any]:
        url = self._url(endpoint)
        try:
            response = self._client.get(url)
        except httpx.HTTPError as exc:
            raise self._api_error("GET", endpoint, None, str(exc)) from exc
        if response.status_code >= 400:
            raise self._api_error("GET", endpoint, response.status_code, _extract_error(response))
        content = response.content
        if len(content) > max_bytes:
            return {
                "ok": False,
                "error": {
                    "type": "attachment_too_large",
                    "message": "Downloaded attachment exceeds TESTRAIL_MAX_ATTACHMENT_BYTES.",
                    "size": len(content),
                    "max_size": max_bytes,
                },
            }
        return {
            "ok": True,
            "content_type": response.headers.get("content-type"),
            "size": len(content),
            "content_base64": base64.b64encode(content).decode("ascii"),
        }

    def _request(
        self,
        method: str,
        endpoint: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        try:
            response = self._client.request(
                method, _url_with_params(self._url(endpoint), params), json=json
            )
        except httpx.HTTPError as exc:
            raise self._api_error(method, endpoint, None, str(exc)) from exc
        return self._handle_response(method, endpoint, response)

    def _handle_response(self, method: str, endpoint: str, response: httpx.Response) -> Any:
        if response.status_code >= 400:
            raise self._api_error(method, endpoint, response.status_code, _extract_error(response))
        if not response.content:
            return {}
        content_type = response.headers.get("content-type", "")
        if "application/json" not in content_type and not response.text.strip().startswith(
            ("{", "[")
        ):
            return {"content_type": content_type, "size": len(response.content)}
        try:
            return json_safe(response.json(), self.config.secrets)
        except ValueError as exc:
            raise self._api_error(
                method, endpoint, response.status_code, "Response was not valid JSON."
            ) from exc

    def _api_error(
        self,
        method: str,
        endpoint: str,
        status_code: int | None,
        message: str,
    ) -> TestRailAPIError:
        return TestRailAPIError(
            method=method,
            endpoint=endpoint,
            status_code=status_code,
            message=redact_text(message, self.config.secrets),
        )

    def _url(self, endpoint: str) -> str:
        return f"{self.config.url}/index.php?/api/v2/{endpoint.lstrip('/')}"


def _clean_params(params: dict[str, Any] | None) -> dict[str, Any] | None:
    if not params:
        return None
    return {key: value for key, value in params.items() if value is not None}


def _url_with_params(url: str, params: dict[str, Any] | None) -> str:
    cleaned = _clean_params(params)
    if not cleaned:
        return url
    return f"{url}&{urlencode(cleaned, doseq=True)}"


def _extract_error(response: httpx.Response) -> str:
    try:
        parsed = response.json()
    except ValueError:
        return response.reason_phrase or "TestRail API request failed."
    if isinstance(parsed, dict):
        error = parsed.get("error")
        if isinstance(error, str):
            return error
    return response.reason_phrase or "TestRail API request failed."
