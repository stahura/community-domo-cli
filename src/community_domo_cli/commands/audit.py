from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request


app = typer.Typer(help="Audit / activity log endpoints (read-only).")


def _to_epoch_ms(value: str) -> int:
    """Accept epoch-ms integer string or ISO date (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)."""
    if value.isdigit():
        return int(value)
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(value, fmt).replace(tzinfo=timezone.utc)
            return int(dt.timestamp() * 1000)
        except ValueError:
            continue
    raise typer.BadParameter(f"Cannot parse date: {value!r}. Use YYYY-MM-DD, YYYY-MM-DDTHH:MM:SS, or epoch-ms.")


@app.command("events")
def list_events(
    ctx: typer.Context,
    object_type: Optional[str] = typer.Option(
        None,
        help="Filter by object type: CARD, PAGE, DATA_SOURCE, BEAST_MODE_FORMULA, CODEENGINE_PACKAGE, USER, etc.",
    ),
    event_type: Optional[str] = typer.Option(
        None,
        help="Filter by event type: VIEWED, CREATED, UPDATED, DELETED, LOGGEDIN, LOGGEDIN_SSO, etc. Omit for BEAST_MODE_FORMULA.",
    ),
    start: Optional[str] = typer.Option(
        None,
        help="Start time as YYYY-MM-DD, YYYY-MM-DDTHH:MM:SS, or epoch-ms.",
    ),
    end: Optional[str] = typer.Option(
        None,
        help="End time as YYYY-MM-DD, YYYY-MM-DDTHH:MM:SS, or epoch-ms.",
    ),
    limit: int = typer.Option(200, min=1, max=200),
    offset: int = typer.Option(0, min=0),
) -> None:
    """List audit events with optional server-side filtering.

    Useful objectType + eventType combinations:
      CARD/VIEWED, PAGE/VIEWED, DATA_SOURCE/VIEWED,
      BEAST_MODE_FORMULA (no eventType), CODEENGINE_PACKAGE/VIEWED,
      USER/LOGGEDIN, USER/LOGGEDIN_SSO
    """
    state: AppState = ctx.obj
    params: dict = {"limit": limit, "offset": offset}
    if object_type:
        params["objectType"] = object_type
    if event_type:
        params["eventType"] = event_type
    if start:
        params["start"] = _to_epoch_ms(start)
    if end:
        params["end"] = _to_epoch_ms(end)
    execute_request(state, "GET", "/audit/v1/user-audits", params=params)
