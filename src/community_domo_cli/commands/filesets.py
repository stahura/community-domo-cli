from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.output import emit
from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="FileSets endpoints (no delete commands).")


@app.command("list")
def list_filesets(
    ctx: typer.Context,
    body: str | None = typer.Option(None, help="Search body JSON."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
    limit: int = typer.Option(50, min=1, max=200),
    offset: int = typer.Option(0, min=0),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file) or {}
    execute_request(
        state,
        "POST",
        "/files/v1/filesets/search",
        params={"limit": limit, "offset": offset},
        json_body=json_body,
    )


@app.command("get")
def get_fileset(ctx: typer.Context, fileset_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/files/v1/filesets/{fileset_id}")


@app.command("files")
def list_files(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
    directory_path: str | None = typer.Option(None),
    immediate_children: bool = typer.Option(True),
    limit: int = typer.Option(50, min=1, max=500),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file) or {}
    params = {
        "directoryPath": directory_path or "",
        "immediateChildren": str(immediate_children).lower(),
        "limit": limit,
    }
    execute_request(state, "POST", f"/files/v1/filesets/{fileset_id}/files/search", params=params, json_body=json_body)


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
    saved = state.client.download(path, output)
    emit({"saved_to": str(saved)}, state.output_format)


@app.command("create")
def create_fileset(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/files/v1/filesets",
        json_body=json_body,
        mutating=True,
        description="Create fileset",
    )


@app.command("upload")
def upload_file(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None, help="Upload metadata JSON."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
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
