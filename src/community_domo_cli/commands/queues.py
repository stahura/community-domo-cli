from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="Domo queue management (no delete commands).")


@app.command("list")
def list_queues(
    ctx: typer.Context,
    archived: bool = typer.Option(False, help="Include archived queues."),
) -> None:
    """List all Domo task queues."""
    state: AppState = ctx.obj
    params = {
        "combineAttributes": "true",
        "archived": "true" if archived else "false",
    }
    execute_request(state, "GET", "/queues/v1", params=params)


@app.command("create")
def create_queue(
    ctx: typer.Context,
    body: str | None = typer.Option(None, help="Queue payload JSON string."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True, help="Path to queue payload JSON file."),
) -> None:
    """Create a Domo queue for user-task routing."""
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/queues/v1",
        json_body=json_body,
        mutating=True,
        description="create queue",
    )
