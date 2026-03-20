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
    developer_token: str
    timeout_seconds: int = 60

    @property
    def base_url(self) -> str:
        return self.instance.rstrip("/")

    def _headers(self) -> dict[str, str]:
        return {
            "X-DOMO-Developer-Token": self.developer_token,
            "Accept": "application/json",
        }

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
            response = client.request(
                method=method.upper(),
                url=url,
                headers=self._headers(),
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
            response = client.get(url, headers=self._headers(), params=params)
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
            401: "Unauthorized (check developer token)",
            403: "Forbidden (missing permission)",
            404: "Not found",
            409: "Conflict",
            429: "Rate limited",
        }.get(status, "API request failed")
        raise DomoApiError(f"{prefix}: {status}", status_code=status, payload=payload)
