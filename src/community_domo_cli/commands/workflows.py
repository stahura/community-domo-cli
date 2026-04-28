from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Workflow model management (no delete commands).")


@app.command("list")
def list_workflows(
    ctx: typer.Context,
    limit: int = typer.Option(50, help="Max models to return."),
    offset: int = typer.Option(0, help="Result offset."),
) -> None:
    """List all workflow models."""
    state: AppState = ctx.obj
    execute_request(state, "GET", "/workflow/v2/models", params={"limit": limit, "offset": offset})


@app.command("get")
def get_workflow(
    ctx: typer.Context,
    workflow_id: str = typer.Argument(..., help="Workflow model UUID."),
) -> None:
    """Get a workflow model by ID."""
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/workflow/v1/models/{workflow_id}", params={"parts": "users"})


@app.command("create")
def create_workflow(
    ctx: typer.Context,
    name: str = typer.Option(..., help="Workflow display name."),
    description: str = typer.Option("", help="Workflow description."),
    version: str = typer.Option("1.0.0", help="Initial version string."),
) -> None:
    """Create a new workflow shell. Returns id and version for subsequent calls."""
    state: AppState = ctx.obj
    payload = {
        "name": name,
        "description": description,
        "versions": [{"version": version}],
    }
    execute_request(
        state,
        "POST",
        "/workflow/v2/models",
        json_body=payload,
        mutating=True,
        description=f"create workflow '{name}'",
    )


@app.command("update-definition")
def update_definition(
    ctx: typer.Context,
    workflow_id: str = typer.Argument(..., help="Workflow model UUID."),
    version: str = typer.Argument(..., help="Workflow version — integer (e.g. 1) or full semver (e.g. 1.0.1)."),
    body: str | None = typer.Option(None, help="Definition JSON string."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True, help="Path to definition JSON file."),
) -> None:
    """Persist a workflow definition onto an existing workflow version (PUT)."""
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update-definition requires --body or --body-file")
    semver = version if "." in version else f"{version}.0.0"
    execute_request(
        state,
        "PUT",
        f"/workflow/v2/models/{workflow_id}/versions/{semver}/definition",
        json_body=json_body,
        mutating=True,
        description=f"update definition for workflow {workflow_id} v{semver}",
    )


@app.command("get-definition")
def get_definition(
    ctx: typer.Context,
    workflow_id: str = typer.Argument(..., help="Workflow model UUID."),
    version: str = typer.Argument(..., help="Workflow version — integer (e.g. 1) or full semver (e.g. 1.0.1)."),
) -> None:
    """Get the stored workflow definition for a specific version (GET)."""
    state: AppState = ctx.obj
    semver = version if "." in version else f"{version}.0.0"
    execute_request(state, "GET", f"/workflow/v2/models/{workflow_id}/versions/{semver}/definition")


@app.command("validate")
def validate_definition(
    ctx: typer.Context,
    body: str | None = typer.Option(None, help="Definition JSON string."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True, help="Path to definition JSON file."),
) -> None:
    """Validate a workflow definition for structural errors (non-mutating)."""
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("validate requires --body or --body-file")
    execute_request(state, "POST", "/workflow/v2/models/validate", json_body=json_body)


@app.command("validate-dataset-query")
def validate_dataset_query(
    ctx: typer.Context,
    workflow_id: str = typer.Argument(..., help="Workflow model UUID."),
    version: int = typer.Argument(..., help="Workflow version number (integer)."),
    dataset: str = typer.Option(..., help="Dataset UUID to validate against."),
    query: str = typer.Option(..., help="SQL query string to validate."),
) -> None:
    """Validate a SQL query against a dataset in the context of a workflow version."""
    state: AppState = ctx.obj
    execute_request(
        state,
        "POST",
        f"/workflow/v1/models/{workflow_id}/versions/{version}/servicetasks/datasetQuery",
        json_body={"variables": {"dataset": dataset, "query": query}},
    )


@app.command("create-form")
def create_form(
    ctx: typer.Context,
    workflow_id: str = typer.Argument(..., help="Workflow model UUID."),
    version: int = typer.Argument(..., help="Workflow version number (integer)."),
    body: str | None = typer.Option(None, help="Form body JSON string."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True, help="Path to form body JSON file."),
) -> None:
    """Create a workflow form (start form or user task form). The returned id is the formId to reference in the definition."""
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create-form requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/forms/v2",
        json_body=json_body,
        mutating=True,
        description=f"create form for workflow {workflow_id} v{version}",
    )


@app.command("get-form")
def get_form(
    ctx: typer.Context,
    form_id: str = typer.Argument(..., help="Form UUID (returned by create-form)."),
) -> None:
    """Get a workflow form by ID to inspect its fields and structure."""
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/forms/v2/{form_id}")


@app.command("list-instances")
def list_instances(
    ctx: typer.Context,
    workflow_id: str = typer.Argument(..., help="Workflow model UUID."),
    limit: int = typer.Option(25, help="Max instances to return."),
    offset: int = typer.Option(0, help="Result offset."),
) -> None:
    """List instances (runs) for a workflow model."""
    state: AppState = ctx.obj
    execute_request(
        state,
        "GET",
        f"/workflow/v1/models/{workflow_id}/instances",
        params={"limit": limit, "offset": offset},
    )


@app.command("instance-get")
def get_instance(
    ctx: typer.Context,
    workflow_id: str = typer.Argument(..., help="Workflow model UUID."),
    instance_id: str = typer.Argument(..., help="Instance (run) ID."),
) -> None:
    """Get details for a specific workflow instance (run)."""
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/workflow/v1/models/{workflow_id}/instances/{instance_id}")


@app.command("list-triggers")
def list_triggers(
    ctx: typer.Context,
    workflow_id: str | None = typer.Option(None, "--workflow-id", help="Filter by workflow model UUID."),
) -> None:
    """List workflow triggers, optionally filtered by workflow."""
    state: AppState = ctx.obj
    params = {"modelId": workflow_id} if workflow_id else None
    execute_request(state, "GET", "/workflow/v2/triggers", params=params)


@app.command("create-trigger")
def create_trigger(
    ctx: typer.Context,
    body: str | None = typer.Option(None, help="Trigger payload JSON string."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True, help="Path to trigger payload JSON file."),
) -> None:
    """Create a workflow trigger (schedule or event)."""
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create-trigger requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/workflow/v2/triggers",
        json_body=json_body,
        mutating=True,
        description="create workflow trigger",
    )
