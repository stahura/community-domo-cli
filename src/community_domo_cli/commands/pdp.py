from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="PDP endpoints (no delete commands).")


@app.command("status")
def status(ctx: typer.Context, dataset_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/query/v2/data-control/{dataset_id}")


@app.command("row-list")
def row_list(ctx: typer.Context, dataset_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    params = {"options": "load_associations,include_open_policy,load_filters,sort"}
    execute_request(state, "GET", f"/query/v1/data-control/{dataset_id}/filter-groups", params=params)


@app.command("row-create")
def row_create(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("row-create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        f"/query/v1/data-control/{dataset_id}/filter-groups",
        json_body=json_body,
        mutating=True,
        description=f"Create row PDP policy for dataset {dataset_id}",
    )


@app.command("row-update")
def row_update(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    policy_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("row-update requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/query/v1/data-control/{dataset_id}/filter-groups/{policy_id}",
        json_body=json_body,
        mutating=True,
        description=f"Update row PDP policy {policy_id}",
    )


@app.command("column-list")
def column_list(ctx: typer.Context, dataset_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/query/v2/data-control/{dataset_id}/policy-group")


@app.command("column-create")
def column_create(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("column-create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        f"/query/v2/data-control/{dataset_id}/policy-group",
        json_body=json_body,
        mutating=True,
        description=f"Create column PDP policy for dataset {dataset_id}",
    )


@app.command("column-update")
def column_update(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    policy_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("column-update requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/query/v2/data-control/{dataset_id}/policy-group/{policy_id}",
        json_body=json_body,
        mutating=True,
        description=f"Update column PDP policy {policy_id}",
    )


@app.command("enable")
def enable_disable(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    enabled: bool = typer.Option(..., help="true to enable, false to disable"),
) -> None:
    state: AppState = ctx.obj
    execute_request(
        state,
        "PUT",
        f"/query/v1/data-control/{dataset_id}",
        json_body={"enabled": enabled},
        mutating=True,
        description=f"Set PDP enabled={enabled} for dataset {dataset_id}",
    )
