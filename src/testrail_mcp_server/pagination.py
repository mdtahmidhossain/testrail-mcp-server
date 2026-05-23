from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from .serialize import compact_item, json_safe


@dataclass(frozen=True, slots=True)
class PageResult:
    items: list[Any]
    metadata: dict[str, Any]
    raw: Any | None = None


def extract_collection(
    response: Any, collection_key: str | None
) -> tuple[list[Any], dict[str, Any]]:
    if isinstance(response, list):
        return response, {"count": len(response), "next_offset": None, "truncated": False}
    if isinstance(response, dict):
        if collection_key and isinstance(response.get(collection_key), list):
            items = response[collection_key]
        else:
            list_values = [value for value in response.values() if isinstance(value, list)]
            items = list_values[0] if list_values else []
        limit = response.get("limit")
        offset = response.get("offset")
        size = response.get("size", len(items))
        raw_links = response.get("_links")
        links: dict[str, Any] = raw_links if isinstance(raw_links, dict) else {}
        next_offset = None
        if links.get("next"):
            next_offset = (offset or 0) + (limit or len(items))
        return items, {
            "limit": limit,
            "offset": offset,
            "count": size,
            "next_offset": next_offset,
            "truncated": False,
        }
    return [], {"count": 0, "next_offset": None, "truncated": False}


def paginate(
    fetch_page: Callable[[int, int], Any],
    *,
    collection_key: str | None,
    limit: int,
    offset: int,
    max_pages: int,
    include_raw: bool = False,
    secrets: tuple[str, ...] = (),
) -> dict[str, Any]:
    items: list[Any] = []
    current_offset = offset
    pages = 0
    next_offset: int | None = offset
    truncated = False
    raw_pages: list[Any] = []

    while pages < max_pages and next_offset is not None:
        response = fetch_page(limit, current_offset)
        raw_pages.append(json_safe(response, secrets))
        page_items, metadata = extract_collection(response, collection_key)
        items.extend(page_items)
        pages += 1

        inferred_next = metadata.get("next_offset")
        if inferred_next is None and len(page_items) == limit and isinstance(response, list):
            inferred_next = current_offset + limit
        if inferred_next is None:
            next_offset = None
        else:
            current_offset = int(inferred_next)
            next_offset = current_offset

    if next_offset is not None:
        truncated = True

    return {
        "items": [compact_item(item, include_raw=include_raw, secrets=secrets) for item in items],
        "pagination": {
            "limit": limit,
            "offset": offset,
            "count": len(items),
            "next_offset": next_offset,
            "truncated": truncated,
            "pages": pages,
        },
        "raw_pages": raw_pages if include_raw else None,
    }
