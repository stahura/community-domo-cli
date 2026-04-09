from __future__ import annotations

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request


app = typer.Typer(help="Streams (dataset schedule + execution health) endpoints.")


@app.command("list")
def list_streams(
    ctx: typer.Context,
    limit: int = typer.Option(50, min=1, max=500),
    offset: int = typer.Option(0, min=0),
) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", "/data/v1/streams", params={"limit": limit, "offset": offset, "fields": "all"})


@app.command("get")
def get_stream(
    ctx: typer.Context,
    stream_id: str = typer.Argument(...),
) -> None:
    """Get full stream detail: schedule, last execution, last successful execution.

    Key fields:
      scheduleExpression    — cron expression
      advancedScheduleJson  — human-readable schedule
      updateMethod          — REPLACE or APPEND
      scheduleState         — ACTIVE, INACTIVE, etc.
      lastExecution.currentState        — SUCCESS, FAILED, etc.
      lastExecution.endedAt             — unix ms of last run
      lastSuccessfulExecution.endedAt   — unix ms of last success (compare to spot stuck failures)
    """
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/data/v1/streams/{stream_id}", params={"fields": "all"})
