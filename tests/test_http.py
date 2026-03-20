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
    client = DomoClient(instance="https://acme.domo.com", developer_token="token")
    with patch("httpx.Client.request", return_value=_response(200, {"ok": True})) as mocked:
        result = client.request("GET", "/test")
        assert result["ok"] is True
        args, kwargs = mocked.call_args
        assert kwargs["headers"]["X-DOMO-Developer-Token"] == "token"


def test_request_raises_api_error_on_failure():
    client = DomoClient(instance="https://acme.domo.com", developer_token="token")
    with patch("httpx.Client.request", return_value=_response(404, {"message": "missing"})):
        with pytest.raises(DomoApiError) as exc:
            client.request("GET", "/missing")
    assert exc.value.status_code == 404
