from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Domoapps (pro-code card instances) endpoints (no delete commands).")


@app.command("context-create")
def context_create(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("context-create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/domoapps/apps/v2/contexts",
        json_body=json_body,
        mutating=True,
        description="Create domoapp context mapping",
        root_path=True,
    )


@app.command("card-create")
def card_create(
    ctx: typer.Context,
    page_id: str = typer.Option(..., help="Page ID to place the card on."),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("card-create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/domoapps/apps/v2",
        params={"fullpage": "false", "pageId": page_id},
        json_body=json_body,
        mutating=True,
        description=f"Create domoapp card on page {page_id}",
        root_path=True,
    )
