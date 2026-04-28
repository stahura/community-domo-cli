from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import typer
from rich.console import Console

from community_domo_cli.output import emit
from community_domo_cli.state import AppState


console = Console()


def require_runtime_config(state: AppState) -> None:
    if state.config_error:
        raise typer.BadParameter(state.config_error)


def load_json_body(body: str | None, body_file: Path | None) -> Any:
    if body and body_file:
        raise typer.BadParameter("Use either --body or --body-file, not both.")
    if body_file:
        try:
            return json.loads(body_file.read_text())
        except json.JSONDecodeError as err:
            raise typer.BadParameter(f"Invalid JSON in --body-file: {body_file}") from err
        except OSError as err:
            raise typer.BadParameter(f"Unable to read --body-file: {body_file}") from err
    if body:
        try:
            return json.loads(body)
        except json.JSONDecodeError as err:
            raise typer.BadParameter("Invalid JSON in --body.") from err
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
    root_path: bool = False,
    transform: Callable[[Any], Any] | None = None,
) -> None:
    if state.dry_run:
        dry_files = (
            {key: (filename, f"<{len(data)} bytes>", content_type) for key, (filename, data, content_type) in files.items()}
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
                "root_path": root_path,
            },
            state.output_format,
        )
        return
    require_runtime_config(state)
    if mutating:
        confirm_mutation(state, description or f"{method.upper()} {path}")
    result = state.client.request(method, path, params=params, json_body=json_body, files=files, root_path=root_path)
    if transform is not None:
        result = transform(result)
    emit(result, state.output_format)
