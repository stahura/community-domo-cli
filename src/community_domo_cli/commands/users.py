from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Users endpoints (no delete commands).")


@app.command("list")
def list_users(
    ctx: typer.Context,
    limit: int = typer.Option(100, min=1, max=500),
    offset: int = typer.Option(0, min=0),
    include_deleted: bool = typer.Option(True),
) -> None:
    state: AppState = ctx.obj
    params = {"limit": limit, "offset": offset, "includeDeleted": str(include_deleted).lower()}
    execute_request(state, "GET", "/identity/v1/users/", params=params)


@app.command("get")
def get_user(
    ctx: typer.Context,
    user_id: int = typer.Argument(...),
    include_deleted: bool = typer.Option(True),
) -> None:
    state: AppState = ctx.obj
    params = {"parts": "DETAILED", "includeDeleted": str(include_deleted).lower()}
    execute_request(state, "GET", f"/identity/v1/users/{user_id}", params=params)


@app.command("search")
def search_users(
    ctx: typer.Context,
    body: str | None = typer.Option(None, help="Inline JSON body."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("search requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/identity/v1/users/search",
        params={"explain": "false"},
        json_body=json_body,
    )


@app.command("create")
def create_user(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
    send_invite: bool = typer.Option(False),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/content/v3/users",
        params={"sendInvite": str(send_invite).lower()},
        json_body=json_body,
        mutating=True,
        description="Create user",
    )


@app.command("list-groups")
def list_groups(
    ctx: typer.Context,
    limit: int = typer.Option(100, min=1, max=500),
    offset: int = typer.Option(0, min=0),
    include_full_membership: bool = typer.Option(False, help="Include full member list."),
) -> None:
    """List Domo groups (useful for resolving group IDs in workflow task assignments)."""
    state: AppState = ctx.obj
    params = {
        "ascending": "true",
        "sort": "name",
        "limit": limit,
        "offset": offset,
        "includeFullMembership": str(include_full_membership).lower(),
    }
    execute_request(state, "GET", "/content/v2/groups/grouplist", params=params)


@app.command("update")
def update_user(
    ctx: typer.Context,
    user_id: int = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update requires --body or --body-file")
    execute_request(
        state,
        "PATCH",
        f"/identity/v1/users/{user_id}",
        json_body=json_body,
        mutating=True,
        description=f"Update user {user_id}",
    )
