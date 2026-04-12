from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="DataFlows endpoints (no delete commands).")


@app.command("list")
def list_dataflows(
    ctx: typer.Context,
    limit: int = typer.Option(100, min=1, max=500),
    offset: int = typer.Option(0, min=0),
    order_by: str = typer.Option("name"),
) -> None:
    state: AppState = ctx.obj
    params = {"limit": limit, "offset": offset, "orderBy": order_by}
    execute_request(state, "GET", "/dataprocessing/v2/dataflows", params=params)


@app.command("get")
def get_dataflow(ctx: typer.Context, dataflow_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/dataprocessing/v2/dataflows/{dataflow_id}")


@app.command("get-definition")
def get_dataflow_definition(ctx: typer.Context, dataflow_id: str = typer.Argument(...)) -> None:
    """Fetch full dataflow definition including actions[] — use this before update."""
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/dataprocessing/v1/dataflows/{dataflow_id}")


@app.command("run")
def run_dataflow(
    ctx: typer.Context,
    dataflow_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    execute_request(
        state,
        "POST",
        f"/dataprocessing/v1/dataflows/{dataflow_id}/executions",
        json_body=json_body,
        mutating=True,
        description=f"Run dataflow {dataflow_id}",
    )


@app.command("executions")
def list_executions(
    ctx: typer.Context,
    dataflow_id: str = typer.Argument(...),
    limit: int = typer.Option(100, min=1, max=500),
    offset: int = typer.Option(0, min=0),
) -> None:
    state: AppState = ctx.obj
    params = {"limit": limit, "offset": offset}
    execute_request(state, "GET", f"/dataprocessing/v1/dataflows/{dataflow_id}/executions", params=params)


@app.command("execution-get")
def get_execution(
    ctx: typer.Context,
    dataflow_id: str = typer.Argument(...),
    execution_id: str = typer.Argument(...),
) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/dataprocessing/v1/dataflows/{dataflow_id}/executions/{execution_id}")


@app.command("create")
def create_dataflow(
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
        "/dataprocessing/v1/dataflows",
        json_body=json_body,
        mutating=True,
        description="Create dataflow",
    )


@app.command("update")
def update_dataflow(
    ctx: typer.Context,
    dataflow_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/dataprocessing/v1/dataflows/{dataflow_id}",
        json_body=json_body,
        mutating=True,
        description=f"Update dataflow {dataflow_id}",
    )
