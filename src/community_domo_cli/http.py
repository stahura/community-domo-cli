from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx


class DomoApiError(RuntimeError):
    def __init__(self, message: str, status_code: int | None = None, payload: Any | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


@dataclass
class DomoClient:
    instance: str
    auth_mode: str = "token"
    developer_token: str | None = None
    refresh_token: str | None = None
    oauth_client_id: str = "domo:internal:devstudio"
    timeout_seconds: int = 60
    _sid_cache: str | None = None

    @property
    def base_url(self) -> str:
        base = self.instance.rstrip("/")
        # Product API collection baseUrl resolves to https://<instance>.domo.com/api.
        if base.endswith("/api"):
            return base
        return f"{base}/api"

    def _headers(self, client: httpx.Client) -> dict[str, str]:
        if self.auth_mode == "token":
            if not self.developer_token:
                raise DomoApiError("Token auth mode selected, but no developer token is configured.")
            return {
                "X-DOMO-Developer-Token": self.developer_token,
                "Accept": "application/json",
            }
        if self.auth_mode == "ryuu-session":
            if self.developer_token:
                return {
                    "X-DOMO-Developer-Token": self.developer_token,
                    "Accept": "application/json",
                }
            sid = self._sid_cache or self._get_sid(client)
            self._sid_cache = sid
            return {
                "X-Domo-Authentication": sid,
                "Accept": "application/json",
            }
        raise DomoApiError(f"Unsupported auth mode: {self.auth_mode}")

    def _get_sid(self, client: httpx.Client) -> str:
        if not self.refresh_token:
            raise DomoApiError("ryuu-session auth requires a refresh token from `domo login`.")
        token_response = client.post(
            f"{self.base_url}/oauth2/token",
            data={
                "client_id": self.oauth_client_id,
                "grant_type": "refresh_token",
                "refresh_token": self.refresh_token,
            },
            headers={"content-type": "application/x-www-form-urlencoded;charset=utf-8"},
        )
        if token_response.status_code >= 400:
            self._raise_api_error(token_response)
        try:
            token_payload = token_response.json()
        except ValueError as err:
            preview = token_response.text[:300]
            raise DomoApiError(
                f"Unable to parse oauth2/token response as JSON (status {token_response.status_code}). "
                f"Body preview: {preview!r}"
            ) from err
        access_token = token_payload.get("access_token")
        if not access_token:
            raise DomoApiError("Unable to obtain access token from refresh token response.")

        sid_response = client.get(
            f"{self.base_url}/oauth2/sid",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if sid_response.status_code >= 400:
            self._raise_api_error(sid_response)
        try:
            sid_payload = sid_response.json()
        except ValueError as err:
            preview = sid_response.text[:300]
            raise DomoApiError(
                f"Unable to parse oauth2/sid response as JSON (status {sid_response.status_code}). "
                f"Body preview: {preview!r}"
            ) from err
        sid = sid_payload.get("sid")
        if not sid:
            raise DomoApiError("Unable to obtain session SID from oauth response.")
        return str(sid)

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: Any | None = None,
    ) -> Any:
        url = f"{self.base_url}{path if path.startswith('/') else '/' + path}"
        with httpx.Client(timeout=self.timeout_seconds) as client:
            headers = self._headers(client)
            response = client.request(
                method=method.upper(),
                url=url,
                headers=headers,
                params=params,
                json=json_body,
            )
            # SID can expire; refresh once on unauthorized in ryuu-session mode.
            if (
                response.status_code == 401
                and self.auth_mode == "ryuu-session"
                and self.refresh_token
                and not self.developer_token
            ):
                self._sid_cache = None
                retry_headers = self._headers(client)
                response = client.request(
                    method=method.upper(),
                    url=url,
                    headers=retry_headers,
                    params=params,
                    json=json_body,
                )
        if response.status_code >= 400:
            self._raise_api_error(response)
        if not response.content:
            return {"ok": True, "status_code": response.status_code}
        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type:
            return response.json()
        return {"raw": response.text}

    def download(self, path: str, output_path: Path, *, params: dict[str, Any] | None = None) -> Path:
        url = f"{self.base_url}{path if path.startswith('/') else '/' + path}"
        with httpx.Client(timeout=self.timeout_seconds) as client:
            response = client.get(url, headers=self._headers(client), params=params)
            if (
                response.status_code == 401
                and self.auth_mode == "ryuu-session"
                and self.refresh_token
                and not self.developer_token
            ):
                self._sid_cache = None
                response = client.get(url, headers=self._headers(client), params=params)
        if response.status_code >= 400:
            self._raise_api_error(response)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(response.content)
        return output_path

    def _raise_api_error(self, response: httpx.Response) -> None:
        payload: Any
        try:
            payload = response.json()
        except ValueError:
            payload = response.text

        status = response.status_code
        prefix = {
            400: "Bad request",
            401: "Unauthorized (check auth mode/token/session)",
            403: "Forbidden (missing permission)",
            404: "Not found",
            409: "Conflict",
            429: "Rate limited",
        }.get(status, "API request failed")
        raise DomoApiError(f"{prefix}: {status}", status_code=status, payload=payload)
