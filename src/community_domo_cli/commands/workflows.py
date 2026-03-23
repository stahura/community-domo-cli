from __future__ import annotations

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request


app = typer.Typer(help="Workflows endpoints (no delete commands).")


@app.command("get")
def get_workflow(ctx: typer.Context, workflow_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/workflow/v1/models/{workflow_id}", params={"parts": "users"})
