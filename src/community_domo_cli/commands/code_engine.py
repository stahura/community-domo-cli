from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Code Engine package endpoints.")


@app.command("get-package")
def get_package(
    ctx: typer.Context,
    package_id: str = typer.Argument(...),
) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/codeengine/v2/packages/{package_id}", params={"parts": "functions"})


@app.command("create-package")
def create_package(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create-package requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/codeengine/v2/packages",
        json_body=json_body,
        mutating=True,
        description="Create Code Engine package",
    )


@app.command("update-version")
def update_version(
    ctx: typer.Context,
    package_id: str = typer.Argument(...),
    version: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update-version requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/codeengine/v2/packages/{package_id}/versions/{version}",
        json_body=json_body,
        mutating=True,
        description=f"Update Code Engine package version {package_id}:{version}",
    )
