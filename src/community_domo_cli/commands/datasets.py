from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="DataSets and Streams endpoints (no delete commands).")


@app.command("list")
def list_datasets(
    ctx: typer.Context,
    limit: int = typer.Option(50, min=1, max=500),
    offset: int = typer.Option(0, min=0),
    include_hidden: bool = typer.Option(True),
    order_by: str = typer.Option("createdAt"),
) -> None:
    state: AppState = ctx.obj
    params = {
        "limit": limit,
        "offset": offset,
        "includeHidden": str(include_hidden).lower(),
        "orderBy": order_by,
        "part": "core,permission,status,pdp,rowcolcount,certification,sharecount,alertcount,dataprovider,features,impactcounts,functions,cryo,warnings,pharos",
    }
    execute_request(state, "GET", "/data/v3/datasources", params=params)


@app.command("get")
def get_dataset(ctx: typer.Context, dataset_id: str = typer.Argument(...), include_all_details: bool = typer.Option(True)) -> None:
    state: AppState = ctx.obj
    params = {"includeAllDetails": str(include_all_details).lower()}
    execute_request(state, "GET", f"/data/v3/datasources/{dataset_id}", params=params)


@app.command("query")
def query_dataset(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("query requires --body or --body-file")
    execute_request(state, "POST", f"/query/v1/execute/{dataset_id}", json_body=json_body)


@app.command("create-stream")
def create_stream(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create-stream requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/data/v1/streams",
        json_body=json_body,
        mutating=True,
        description="Create stream and dataset",
    )


@app.command("run-stream")
def run_stream(
    ctx: typer.Context,
    stream_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    execute_request(
        state,
        "POST",
        f"/data/v1/streams/{stream_id}/executions",
        json_body=json_body,
        mutating=True,
        description=f"Run stream {stream_id}",
    )


@app.command("update-properties")
def update_properties(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update-properties requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/data/v3/datasources/{dataset_id}/properties",
        json_body=json_body,
        mutating=True,
        description=f"Update dataset properties {dataset_id}",
    )


@app.command("update-owner")
def update_owner(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update-owner requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/data/v2/datasources/{dataset_id}/responsibleUsers",
        json_body=json_body,
        mutating=True,
        description=f"Update dataset owner {dataset_id}",
    )
