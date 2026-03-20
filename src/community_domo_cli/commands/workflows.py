from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Workflows endpoints (no delete commands).")


@app.command("list")
def list_workflows(ctx: typer.Context) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", "/workflow/v1/models")


@app.command("get")
def get_workflow(ctx: typer.Context, workflow_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/workflow/v1/models/{workflow_id}", params={"parts": "users"})


@app.command("run")
def run_workflow(
    ctx: typer.Context,
    trigger_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    execute_request(
        state,
        "POST",
        f"/workflow/v2/triggers/{trigger_id}/activate",
        json_body=json_body,
        mutating=True,
        description=f"Run workflow trigger {trigger_id}",
    )


@app.command("executions")
def list_executions(
    ctx: typer.Context,
    model_id: str | None = typer.Option(None),
    status: str | None = typer.Option(None, help="Comma-delimited statuses."),
    trigger_types: str | None = typer.Option(None, help="Comma-delimited trigger types."),
) -> None:
    state: AppState = ctx.obj
    params = {}
    if model_id:
        params["modelId"] = model_id
    if status:
        params["status"] = status
    if trigger_types:
        params["triggerTypes"] = trigger_types
    execute_request(state, "GET", "/workflow/v2/executions", params=params)


@app.command("execution-get")
def get_execution(ctx: typer.Context, execution_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/workflow/v2/executions/{execution_id}")


@app.command("triggers")
def list_triggers(ctx: typer.Context, workflow_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/workflow/v2/triggers/model/{workflow_id}")


@app.command("create")
def create_workflow(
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
        "/workflow/v2/models",
        json_body=json_body,
        mutating=True,
        description="Create workflow",
    )


@app.command("update")
def update_workflow(
    ctx: typer.Context,
    workflow_id: str = typer.Argument(...),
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
        f"/workflow/v1/models/{workflow_id}",
        json_body=json_body,
        mutating=True,
        description=f"Update workflow {workflow_id}",
    )
