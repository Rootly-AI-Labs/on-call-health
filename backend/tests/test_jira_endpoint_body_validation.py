import asyncio
import json

from fastapi import HTTPException, Request

from app.api.endpoints.jira import validate_jira_token


def _request(payload):
    body = json.dumps(payload).encode()

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    return Request({"type": "http", "method": "POST", "headers": [], "query_string": b""}, receive)


def _call(payload):
    return asyncio.run(validate_jira_token(_request(payload), current_user=None, db=None))


def test_non_string_site_url_returns_format_error():
    result = _call({"token": "t", "site_url": 123, "email": "a@b.c"})
    assert result["valid"] is False and result["error_type"] == "format"


def test_non_object_body_is_rejected_with_400():
    try:
        _call(["not", "an", "object"])
    except HTTPException as exc:
        assert exc.status_code == 400
    else:
        raise AssertionError("expected HTTPException")
