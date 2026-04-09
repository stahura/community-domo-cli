from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.output import emit
from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body, require_runtime_config


app = typer.Typer(help="FileSets endpoints (no delete commands).")


@app.command("get")
def get_fileset(ctx: typer.Context, fileset_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/files/v1/filesets/{fileset_id}")


@app.command("file-get")
def get_file(ctx: typer.Context, fileset_id: str = typer.Argument(...), file_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/files/v1/filesets/{fileset_id}/files/{file_id}")


@app.command("download")
def download_file(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    file_id: str = typer.Argument(...),
    output: Path = typer.Option(..., dir_okay=False, writable=True, help="Output file path."),
) -> None:
    state: AppState = ctx.obj
    path = f"/files/v1/filesets/{fileset_id}/files/{file_id}/download"
    if state.dry_run:
        emit(
            {
                "dry_run": True,
                "method": "GET",
                "path": path,
                "output": str(output),
                "mutating": False,
            },
            state.output_format,
        )
        return
    require_runtime_config(state)
    saved = state.client.download(path, output)
    emit({"saved_to": str(saved)}, state.output_format)


@app.command("upload")
def upload_file(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None, help="Upload metadata JSON."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    """Create/upload file metadata only.

    TODO(review-followup-3): Add multipart binary upload support using
    form-data fields `file` and `createFileRequest`.
    """
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("upload requires --body or --body-file")
    execute_request(
        state,
        "POST",
        f"/files/v1/filesets/{fileset_id}/files",
        json_body=json_body,
        mutating=True,
        description=f"Upload file into fileset {fileset_id}",
    )
