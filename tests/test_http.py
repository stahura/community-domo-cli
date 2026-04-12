from __future__ import annotations

from unittest.mock import patch

import httpx
import pytest

from community_domo_cli.http import DomoApiError, DomoClient


def _response(status_code: int, json_payload: dict | None = None) -> httpx.Response:
    request = httpx.Request("GET", "https://acme.domo.com/test")
    if json_payload is None:
        return httpx.Response(status_code=status_code, request=request, text="error")
    return httpx.Response(status_code=status_code, request=request, json=json_payload)


def test_request_returns_json():
    client = DomoClient(instance="https://acme.domo.com", auth_mode="ryuu-session", developer_token="token")
    with patch("httpx.Client.request", return_value=_response(200, {"ok": True})) as mocked:
        result = client.request("GET", "/test")
        assert result["ok"] is True
        _, kwargs = mocked.call_args
        assert kwargs["headers"]["X-DOMO-Developer-Token"] == "token"


def test_request_raises_api_error_on_failure():
    client = DomoClient(instance="https://acme.domo.com", auth_mode="ryuu-session", developer_token="token")
    with patch("httpx.Client.request", return_value=_response(404, {"message": "missing"})):
        with pytest.raises(DomoApiError) as exc:
            client.request("GET", "/missing")
    assert exc.value.status_code == 404


def test_ryuu_session_exchanges_refresh_token_for_sid():
    client = DomoClient(instance="https://acme.domo.com", auth_mode="ryuu-session", refresh_token="rtok")
    oauth_resp = httpx.Response(
        200,
        request=httpx.Request("POST", "https://acme.domo.com/api/oauth2/token"),
        json={"access_token": "atok"},
    )
    sid_resp = httpx.Response(
        200,
        request=httpx.Request("GET", "https://acme.domo.com/api/oauth2/sid"),
        json={"sid": "sid-123"},
    )
    api_resp = httpx.Response(200, request=httpx.Request("GET", "https://acme.domo.com/test"), json={"ok": True})

    with patch("httpx.Client.post", return_value=oauth_resp) as mock_post, patch(
        "httpx.Client.get", return_value=sid_resp
    ) as mock_get, patch("httpx.Client.request", return_value=api_resp) as mock_request:
        result = client.request("GET", "/test")
        assert result["ok"] is True
        _, kwargs = mock_request.call_args
        assert kwargs["headers"]["X-Domo-Authentication"] == "sid-123"
        assert mock_post.called
        assert mock_get.called


def test_ryuu_session_devtoken_uses_developer_header():
    client = DomoClient(
        instance="https://acme.domo.com",
        auth_mode="ryuu-session",
        developer_token="dev-token-from-ryuu",
    )
    with patch("httpx.Client.request", return_value=_response(200, {"ok": True})) as mocked:
        client.request("GET", "/test")
        _, kwargs = mocked.call_args
        assert kwargs["headers"]["X-DOMO-Developer-Token"] == "dev-token-from-ryuu"


def test_request_with_files_uses_multipart_not_json():
    client = DomoClient(instance="https://acme.domo.com", auth_mode="ryuu-session", developer_token="token")
    with patch("httpx.Client.request", return_value=_response(200, {"ok": True})) as mocked:
        client.request(
            "POST",
            "/upload",
            files={"file": ("a.txt", b"abc", "text/plain")},
        )
        _, kwargs = mocked.call_args
        assert "files" in kwargs
        assert kwargs["files"]["file"][0] == "a.txt"
        assert "json" not in kwargs


def test_request_root_path_bypasses_api_prefix():
    client = DomoClient(instance="https://acme.domo.com", auth_mode="ryuu-session", developer_token="token")
    with patch("httpx.Client.request", return_value=_response(200, {"ok": True})) as mocked:
        client.request("POST", "/domoapps/apps/v2/contexts", root_path=True)
        _, kwargs = mocked.call_args
        assert kwargs["url"] == "https://acme.domo.com/domoapps/apps/v2/contexts"


def test_request_without_root_path_uses_api_prefix():
    client = DomoClient(instance="https://acme.domo.com", auth_mode="ryuu-session", developer_token="token")
    with patch("httpx.Client.request", return_value=_response(200, {"ok": True})) as mocked:
        client.request("GET", "/data/v3/datasources")
        _, kwargs = mocked.call_args
        assert kwargs["url"] == "https://acme.domo.com/api/data/v3/datasources"
