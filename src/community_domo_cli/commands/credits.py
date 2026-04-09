from __future__ import annotations

from datetime import date

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request


app = typer.Typer(help="Credit usage reporting endpoints (read-only).")


@app.command("usage")
def get_usage(
    ctx: typer.Context,
    start: str = typer.Option(
        ...,
        help="Start date as YYYY-MM-DD. Granularity is monthly — any day in a month returns the full month.",
    ),
    end: str = typer.Option(
        default_factory=lambda: date.today().isoformat(),
        help="End date as YYYY-MM-DD. Defaults to today.",
    ),
) -> None:
    """Fetch credit consumption by month and credit type.

    Response rows: {month, creditType, creditsUsed}

    Known credit types: standard, legacy, materialized_rows,
    subscriber_instance, domo_ai, virtual_rows, manual

    For cross-instance reporting, run this command once per instance
    using --instance and --token flags.
    """
    state: AppState = ctx.obj
    execute_request(
        state,
        "GET",
        "/metrics/v1/usage/credits/reports/usage",
        params={"startDate": start, "endDate": end},
    )
