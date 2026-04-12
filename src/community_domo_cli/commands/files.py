from __future__ import annotations

import mimetypes
from pathlib import Path

import typer

from community_domo_cli.output import emit
from community_domo_cli.state import AppState
from community_domo_cli.utils import confirm_mutation, require_runtime_config


app = typer.Typer(help="Data file upload endpoints (no delete commands).")


@app.command("upload")
def upload_file(
    ctx: typer.Context,
    file_path: Path = typer.Option(
        ...,
        exists=True,
        dir_okay=False,
        readable=True,
        help="Local file to upload.",
    ),
) -> None:
    """Upload a file (PNG, etc.) and get back a dataFileId."""
    state: AppState = ctx.obj
    api_path = "/data/v1/data-files"
    if state.dry_run:
        emit(
            {
                "dry_run": True,
                "method": "POST",
                "path": api_path,
                "file": str(file_path),
                "file_size_bytes": file_path.stat().st_size,
                "mutating": True,
            },
            state.output_format,
        )
        return
    require_runtime_config(state)
    confirm_mutation(state, f"Upload '{file_path.name}' to data file service")
    content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    file_bytes = file_path.read_bytes()
    files = {"file": (file_path.name, file_bytes, content_type)}
    result = state.client.request("POST", api_path, files=files)
    emit(result, state.output_format)
