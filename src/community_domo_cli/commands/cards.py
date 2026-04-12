from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Cards endpoints (no delete commands).")


@app.command("list")
def list_cards(ctx: typer.Context, body: str | None = typer.Option(None), body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True)) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("list requires --body or --body-file (search payload)")
    execute_request(state, "POST", "/search/v1/query", json_body=json_body)


@app.command("get")
def get_card(ctx: typer.Context, card_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", "/content/v1/cards", params={"urns": card_id})


@app.command("access")
def get_access(ctx: typer.Context, card_id: str = typer.Argument(...), expand_users: bool = typer.Option(False)) -> None:
    state: AppState = ctx.obj
    execute_request(
        state,
        "GET",
        f"/content/v1/share/accesslist/badge/{card_id}",
        params={"expandUsers": str(expand_users).lower()},
    )


@app.command("create")
def create_card(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
    page_id: str | None = typer.Option(None, help="Page ID to associate the card with."),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create requires --body or --body-file")
    params = {"pageId": page_id} if page_id else None
    execute_request(
        state,
        "PUT",
        "/content/v3/cards/kpi",
        params=params,
        json_body=json_body,
        mutating=True,
        description="Create card",
    )


@app.command("update")
def update_card(
    ctx: typer.Context,
    card_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
    page_id: str | None = typer.Option(None, help="Page ID to associate the card with."),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update requires --body or --body-file")
    params = {"pageId": page_id} if page_id else None
    execute_request(
        state,
        "PUT",
        f"/content/v3/cards/kpi/{card_id}",
        params=params,
        json_body=json_body,
        mutating=True,
        description=f"Update card {card_id}",
    )


@app.command("definition")
def get_definition(
    ctx: typer.Context,
    card_id: str = typer.Argument(...),
) -> None:
    """Read the full card definition (subscriptions, formulas, charts, controls, etc.)."""
    state: AppState = ctx.obj
    execute_request(
        state,
        "PUT",
        "/content/v3/cards/kpi/definition",
        json_body={"dynamicText": True, "variables": True, "urn": card_id},
    )


@app.command("share")
def share_card(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
    send_email: bool = typer.Option(False),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("share requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/content/v1/share",
        params={"sendEmail": str(send_email).lower()},
        json_body=json_body,
        mutating=True,
        description="Share card access",
    )
