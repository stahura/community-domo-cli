from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from community_domo_cli.output import emit
from community_domo_cli.state import AppState
from community_domo_cli.utils import confirm_mutation, execute_request, require_runtime_config


app = typer.Typer(help="FileSets endpoints (no delete commands).")


@app.command("search")
def search_filesets(
    ctx: typer.Context,
    limit: Annotated[int, typer.Option(help="Max results to return.")] = 100,
    offset: Annotated[int, typer.Option(help="Pagination offset.")] = 0,
    name: Annotated[str | None, typer.Option(help="Filter by name (LIKE match).")] = None,
) -> None:
    """Search / list filesets, optionally filtered by name."""
    state: AppState = ctx.obj
    body: dict[str, object] = {
        "fieldSort": [{"field": "updated", "order": "DESC"}],
        "filters": [],
        "dateFilters": [],
    }
    if name:
        filters = body["filters"]
        if isinstance(filters, list):
            filters.append({"field": "name", "value": [name], "operator": "LIKE"})
    execute_request(
        state,
        "POST",
        "/files/v1/filesets/search",
        params={"limit": limit, "offset": offset},
        json_body=body,
    )


@app.command("get")
def get_fileset(ctx: typer.Context, fileset_id: str = typer.Argument(...)) -> None:
    """Get fileset metadata by ID."""
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/files/v1/filesets/{fileset_id}")


@app.command("create")
def create_fileset(
    ctx: typer.Context,
    name: Annotated[str, typer.Option(help="Fileset name.")],
    description: Annotated[str | None, typer.Option(help="Optional description.")] = None,
    connector: Annotated[str, typer.Option(help="Connector type for fileset creation.")] = "DOMO",
) -> None:
    """Create a new fileset container."""
    state: AppState = ctx.obj
    body: dict[str, str] = {"name": name, "connector": connector}
    if description:
        body["description"] = description
    execute_request(
        state,
        "POST",
        "/files/v1/filesets",
        json_body=body,
        mutating=True,
        description=f"Create fileset '{name}'",
    )


@app.command("file-get")
def get_file(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    file_id: str = typer.Argument(...),
) -> None:
    """Get a file's metadata by fileset ID and file ID."""
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/files/v1/filesets/{fileset_id}/files/{file_id}")


@app.command("file-get-by-path")
def get_file_by_path(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    path: Annotated[str, typer.Option(help="File path within the fileset (for example /reports/march.pdf)")] = ...,
) -> None:
    """Get a file's metadata by its path within the fileset."""
    state: AppState = ctx.obj
    execute_request(
        state,
        "GET",
        f"/files/v1/filesets/{fileset_id}/path",
        params={"path": path},
    )


@app.command("files-search")
def search_files(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    directory_path: Annotated[str | None, typer.Option(help="Restrict to this directory path.")] = None,
    immediate_children: Annotated[bool, typer.Option(help="Return only direct children, not recursive.")] = False,
    limit: Annotated[int, typer.Option(help="Max results per page.")] = 100,
    next_token: Annotated[str | None, typer.Option(help="Pagination token from a previous response.")] = None,
    name: Annotated[str | None, typer.Option(help="Filter by filename (LIKE match).")] = None,
) -> None:
    """List or search files within a fileset."""
    state: AppState = ctx.obj
    params: dict[str, str | int] = {"limit": limit}
    if directory_path:
        params["directoryPath"] = directory_path
    if immediate_children:
        params["immediateChildren"] = "true"
    if next_token:
        params["next"] = next_token
    body: dict[str, object] = {
        "fieldSort": [{"field": "created", "order": "DESC"}],
        "filters": [],
        "dateFilters": [],
    }
    if name:
        filters = body["filters"]
        if isinstance(filters, list):
            filters.append({"field": "name", "value": [name], "operator": "LIKE"})
    execute_request(
        state,
        "POST",
        f"/files/v1/filesets/{fileset_id}/files/search",
        params=params,
        json_body=body,
    )


@app.command("download")
def download_file(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    file_id: str = typer.Argument(...),
    output: Path = typer.Option(..., dir_okay=False, writable=True, help="Output file path."),
) -> None:
    """Download a file to disk by fileset ID and file ID."""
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
    file_path: Path = typer.Option(
        ...,
        exists=True,
        dir_okay=False,
        readable=True,
        help="Local file to upload.",
    ),
    directory_path: Annotated[str, typer.Option(help="Target directory path in the fileset.")] = "/",
) -> None:
    """Upload a binary file into a fileset directory."""
    state: AppState = ctx.obj
    api_path = f"/files/v1/filesets/{fileset_id}/files"
    if state.dry_run:
        emit(
            {
                "dry_run": True,
                "method": "POST",
                "path": api_path,
                "file": str(file_path),
                "file_size_bytes": file_path.stat().st_size,
                "directory_path": directory_path,
                "mutating": True,
            },
            state.output_format,
        )
        return
    require_runtime_config(state)
    confirm_mutation(state, f"Upload '{file_path.name}' into fileset {fileset_id} at {directory_path}")
    file_bytes = file_path.read_bytes()
    files = {
        "file": (file_path.name, file_bytes, "application/octet-stream"),
        "createFileRequest": (
            "createFileRequest",
            json.dumps({"directoryPath": directory_path}).encode(),
            "application/json",
        ),
    }
    result = state.client.request("POST", api_path, files=files)
    emit(result, state.output_format)


@app.command("query")
def query_files(
    ctx: typer.Context,
    fileset_id: str = typer.Argument(...),
    query: Annotated[str, typer.Option(help="Natural-language query against file content.")] = ...,
    directory_path: Annotated[str | None, typer.Option(help="Restrict search to this directory.")] = None,
    top_k: Annotated[int, typer.Option(help="Number of matching results to return.")] = 5,
) -> None:
    """AI-powered semantic search over fileset content (requires aiEnabled fileset)."""
    body: dict[str, object] = {"query": query, "topK": top_k}
    if directory_path:
        body["directoryPath"] = directory_path
    execute_request(
        ctx.obj,
        "POST",
        f"/files/v1/filesets/{fileset_id}/query",
        json_body=body,
    )
