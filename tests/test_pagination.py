from __future__ import annotations

from testrail_mcp_server.pagination import extract_collection, paginate


def test_extract_collection_from_new_style_response():
    items, metadata = extract_collection(
        {
            "offset": 0,
            "limit": 2,
            "size": 2,
            "_links": {"next": "next"},
            "cases": [{"id": 1}, {"id": 2}],
        },
        "cases",
    )

    assert items == [{"id": 1}, {"id": 2}]
    assert metadata["next_offset"] == 2


def test_paginate_stops_and_reports_truncation():
    def fetch(limit: int, offset: int):
        return [{"id": offset}, {"id": offset + 1}]

    result = paginate(fetch, collection_key=None, limit=2, offset=0, max_pages=2)

    assert result["pagination"]["count"] == 4
    assert result["pagination"]["next_offset"] == 4
    assert result["pagination"]["truncated"] is True
