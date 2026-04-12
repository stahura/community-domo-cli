from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.output import emit
from community_domo_cli.utils import confirm_mutation, execute_request, load_json_body, require_runtime_config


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


@app.command("create")
def create_app(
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
        "/content/v1/dataapps",
        json_body=json_body,
        mutating=True,
        description="Create App Studio app",
    )


@app.command("update")
def update_app(
    ctx: typer.Context,
    app_id: str = typer.Argument(...),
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
        f"/content/v1/dataapps/{app_id}",
        params={"includeHiddenViews": "true"},
        json_body=json_body,
        mutating=True,
        description=f"Update App Studio app {app_id}",
    )


@app.command("view-update")
def update_view(
    ctx: typer.Context,
    app_id: str = typer.Argument(...),
    view_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("view-update requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/content/v1/dataapps/{app_id}/views/{view_id}",
        json_body=json_body,
        mutating=True,
        description=f"Update view {view_id} in app {app_id}",
    )


@app.command("layout-get")
def get_layout(
    ctx: typer.Context,
    app_id: str = typer.Argument(...),
    view_id: str = typer.Argument(...),
) -> None:
    state: AppState = ctx.obj
    # app_id is accepted for CLI consistency but the v4 endpoint uses view_id as pageId
    execute_request(state, "GET", f"/content/v4/pages/{view_id}/layouts")


@app.command("layout-set")
def set_layout(
    ctx: typer.Context,
    app_id: str = typer.Argument(...),
    view_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("layout-set requires --body or --body-file")
    layout_id = json_body.get("layoutId") if isinstance(json_body, dict) else None
    if not layout_id:
        raise typer.BadParameter("Body must include layoutId. Run layout-get first to obtain the full layout object.")
    if state.dry_run:
        emit(
            {
                "dry_run": True,
                "steps": [
                    {"method": "PUT", "path": f"/content/v4/pages/layouts/{layout_id}/writelock", "json_body": {}},
                    {"method": "PUT", "path": f"/content/v4/pages/layouts/{layout_id}", "json_body": json_body},
                    {"method": "DELETE", "path": f"/content/v4/pages/layouts/{layout_id}/writelock"},
                ],
                "description": f"Set layout {layout_id} (view {view_id} in app {app_id})",
            },
            state.output_format,
        )
        return
    require_runtime_config(state)
    confirm_mutation(state, f"Set layout {layout_id} (view {view_id} in app {app_id})")
    state.client.request("PUT", f"/content/v4/pages/layouts/{layout_id}/writelock", json_body={})
    try:
        result = state.client.request("PUT", f"/content/v4/pages/layouts/{layout_id}", json_body=json_body)
    finally:
        state.client.request("DELETE", f"/content/v4/pages/layouts/{layout_id}/writelock")
    emit(result, state.output_format)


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
