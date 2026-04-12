from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Pages (Dashboards) endpoints (no delete commands).")


@app.command("list")
def list_pages(
    ctx: typer.Context,
    limit: int = typer.Option(100, min=1, max=500),
    skip: int = typer.Option(0, min=0),
) -> None:
    state: AppState = ctx.obj
    execute_request(
        state,
        "POST",
        "/content/v1/pages/adminsummary",
        params={"limit": limit, "skip": skip},
        json_body={},
    )


@app.command("get")
def get_page(ctx: typer.Context, page_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/content/v1/pages/{page_id}")


@app.command("access")
def get_access(ctx: typer.Context, page_id: str = typer.Argument(...), expand_users: bool = typer.Option(False)) -> None:
    state: AppState = ctx.obj
    execute_request(
        state,
        "GET",
        f"/content/v1/share/accesslist/page/{page_id}",
        params={"expandUsers": str(expand_users).lower()},
    )


@app.command("create")
def create_page(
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
        "/content/v1/pages",
        json_body=json_body,
        mutating=True,
        description="Create page",
    )


@app.command("update")
def update_page(
    ctx: typer.Context,
    page_id: str = typer.Argument(...),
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
        f"/content/v1/pages/{page_id}",
        json_body=json_body,
        mutating=True,
        description=f"Update page {page_id}",
    )


@app.command("nav-get")
def get_navigation(ctx: typer.Context) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", "/content/v2/pages/navigation")


@app.command("nav-reorder")
def reorder_navigation(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter('nav-reorder requires --body or --body-file. Body shape: {"pageOrderMap": {"0": "id1,id2,id3"}}')
    execute_request(
        state,
        "PUT",
        "/content/v1/pages/pageorder",
        json_body=json_body,
        mutating=True,
        description="Reorder page navigation",
    )


@app.command("list-cards")
def list_cards(ctx: typer.Context, page_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/content/v3/stacks/{page_id}/cards")


@app.command("add-card")
def add_card(
    ctx: typer.Context,
    page_id: str = typer.Argument(...),
    card_id: str = typer.Argument(...),
) -> None:
    state: AppState = ctx.obj
    execute_request(
        state,
        "POST",
        f"/content/v1/pages/{page_id}/cards/{card_id}",
        json_body={},
        mutating=True,
        description=f"Add card {card_id} to page {page_id}",
    )


@app.command("share")
def share_page(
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
        description="Share page access",
    )
