from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Beast Modes (calculated fields / functions) endpoints (no delete commands).")


@app.command("validate")
def validate_formula(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    """Validate a beast mode formula against a dataset schema.

    Body must include dataSourceId, columns array, and formulas object.
    """
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("validate requires --body or --body-file")
    execute_request(state, "POST", "/query/v1/functions/validateFormulas", json_body=json_body)


@app.command("create")
def create_beast_mode(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    """Create a beast mode (calculated field) on a dataset.

    Body must include name, expression, dataType, links (with dataSourceId), and owner.
    """
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/query/v1/functions/template",
        params={"strict": "false"},
        json_body=json_body,
        mutating=True,
        description="Create beast mode on dataset",
    )


@app.command("list")
def list_beast_modes(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    """Search beast modes / functions. Body is a search payload with filters."""
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("list requires --body or --body-file (search payload)")
    execute_request(state, "POST", "/query/v1/functions/search", json_body=json_body)


@app.command("get")
def get_beast_mode(
    ctx: typer.Context,
    function_id: str = typer.Argument(..., help="Beast mode / function template ID."),
    include_hidden: bool = typer.Option(False),
) -> None:
    """Get a single beast mode by ID."""
    state: AppState = ctx.obj
    params = {}
    if include_hidden:
        params["hidden"] = "true"
    execute_request(state, "GET", f"/query/v1/functions/template/{function_id}", params=params or None)


@app.command("update")
def update_beast_mode(
    ctx: typer.Context,
    function_id: str = typer.Argument(..., help="Beast mode / function template ID."),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    """Update an existing beast mode (expression, name, lock status, etc.)."""
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/query/v1/functions/template/{function_id}",
        params={"strict": "false"},
        json_body=json_body,
        mutating=True,
        description=f"Update beast mode {function_id}",
    )


@app.command("usage")
def get_usage(
    ctx: typer.Context,
    function_id: str = typer.Argument(..., help="Beast mode / function template ID."),
) -> None:
    """Get card usage for a beast mode (which cards reference it)."""
    state: AppState = ctx.obj
    execute_request(
        state,
        "GET",
        "/content/v2/cards/formulausage",
        params={"formulaId": function_id},
    )
