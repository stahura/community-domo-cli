from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import typer
from rich.console import Console

from community_domo_cli.output import emit
from community_domo_cli.state import AppState


console = Console()


def load_json_body(body: str | None, body_file: Path | None) -> Any:
    if body and body_file:
        raise typer.BadParameter("Use either --body or --body-file, not both.")
    if body_file:
        return json.loads(body_file.read_text())
    if body:
        return json.loads(body)
    return None


def confirm_mutation(state: AppState, action: str) -> None:
    if state.assume_yes:
        return
    if not typer.confirm(f"Execute mutating action: {action}?", default=False):
        raise typer.Abort()


def execute_request(
    state: AppState,
    method: str,
    path: str,
    *,
    params: dict[str, Any] | None = None,
    json_body: Any | None = None,
    files: dict[str, tuple[str, bytes, str]] | None = None,
    mutating: bool = False,
    description: str | None = None,
) -> None:
    if state.dry_run:
        dry_files = (
            {k: (fname, f"<{len(data)} bytes>", ct) for k, (fname, data, ct) in files.items()}
            if files
            else None
        )
        emit(
            {
                "dry_run": True,
                "method": method.upper(),
                "path": path,
                "params": params or {},
                "json_body": json_body,
                "files": dry_files,
                "mutating": mutating,
                "description": description,
            },
            state.output_format,
        )
        return
    if mutating:
        confirm_mutation(state, description or f"{method.upper()} {path}")
    result = state.client.request(method, path, params=params, json_body=json_body, files=files)
    emit(result, state.output_format)
