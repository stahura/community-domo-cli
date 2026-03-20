from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="App Studio endpoints (no delete commands).")


@app.command("list")
def list_apps(ctx: typer.Context, include_hidden_views: bool = typer.Option(True), authoring: bool = typer.Option(True)) -> None:
    state: AppState = ctx.obj
    params = {
        "includeHiddenViews": str(include_hidden_views).lower(),
        "authoring": str(authoring).lower(),
    }
    execute_request(state, "GET", "/content/v1/dataapps", params=params)


@app.command("get")
def get_app(ctx: typer.Context, app_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/content/v1/dataapps/{app_id}")


@app.command("access")
def get_access(ctx: typer.Context, app_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/content/v1/dataapps/{app_id}/access")


@app.command("create-view")
def create_view(
    ctx: typer.Context,
    app_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create-view requires --body or --body-file")
    execute_request(
        state,
        "POST",
        f"/content/v1/dataapps/{app_id}/views",
        json_body=json_body,
        mutating=True,
        description=f"Create app-studio view in {app_id}",
    )


@app.command("duplicate")
def duplicate_app(ctx: typer.Context, app_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(
        state,
        "PUT",
        f"/content/v1/dataapps/{app_id}/duplicate",
        json_body={},
        mutating=True,
        description=f"Duplicate app-studio app {app_id}",
    )
