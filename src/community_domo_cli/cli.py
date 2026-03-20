from __future__ import annotations

from pathlib import Path
from typing import Any

import typer
from rich.console import Console

from community_domo_cli import __version__
from community_domo_cli.commands import app_studio, appdb, cards, dataflows, datasets, filesets, pages, pdp, users, workflows
from community_domo_cli.config import CONFIG_FILE, list_profiles, resolve_config, set_profile
from community_domo_cli.http import DomoApiError, DomoClient
from community_domo_cli.output import emit
from community_domo_cli.state import AppState


console = Console()
app = typer.Typer(
    help=(
        "Unofficial community CLI for Domo Product APIs.\n"
        "Not owned, supported, or endorsed by Domo."
    )
)
config_app = typer.Typer(help="Manage local CLI profiles.")
app.add_typer(config_app, name="config")

app.add_typer(users.app, name="users")
app.add_typer(datasets.app, name="datasets")
app.add_typer(dataflows.app, name="dataflows")
app.add_typer(workflows.app, name="workflows")
app.add_typer(pdp.app, name="pdp")
app.add_typer(appdb.app, name="appdb")
app.add_typer(filesets.app, name="filesets")
app.add_typer(pages.app, name="pages")
app.add_typer(app_studio.app, name="app-studio")
app.add_typer(cards.app, name="cards")


@app.callback()
def main(
    ctx: typer.Context,
    instance: str | None = typer.Option(None, help="Domo instance host or URL."),
    token: str | None = typer.Option(None, help="Domo developer token."),
    profile: str | None = typer.Option(None, help="Profile name from local config."),
    output: str = typer.Option("json", help="Output format: json, table, yaml."),
    dry_run: bool = typer.Option(False, help="Print request payloads without sending API calls."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation prompt for mutating actions."),
    version: bool = typer.Option(False, "--version", help="Print version and exit."),
) -> None:
    if version:
        console.print(__version__)
        raise typer.Exit(0)

    if ctx.invoked_subcommand == "config":
        return

    try:
        resolved = resolve_config(profile, instance, token)
    except ValueError as err:
        raise typer.BadParameter(str(err)) from err

    client = DomoClient(instance=resolved.instance, developer_token=resolved.developer_token)
    ctx.obj = AppState(client=client, output_format=output, dry_run=dry_run, assume_yes=yes)


@config_app.command("set-profile")
def set_profile_command(
    name: str = typer.Option("default", help="Profile name."),
    instance: str = typer.Option(..., help="Instance host, e.g. myco or myco.domo.com"),
    token: str = typer.Option(..., help="Developer token"),
    make_default: bool = typer.Option(False, help="Set this profile as default"),
) -> None:
    set_profile(name=name, instance=instance, developer_token=token, make_default=make_default)
    emit({"saved_profile": name, "default": make_default, "config_file": str(CONFIG_FILE)}, "json")


@config_app.command("list")
def list_profiles_command() -> None:
    emit({"config_file": str(CONFIG_FILE), "profiles": list_profiles()}, "json")


@app.command("raw")
def raw_request(
    ctx: typer.Context,
    method: str = typer.Argument(..., help="HTTP method"),
    path: str = typer.Argument(..., help="API path, e.g. /data/v3/datasources"),
    params: str | None = typer.Option(None, help="JSON params object"),
    body: str | None = typer.Option(None, help="JSON body object"),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
    mutating: bool = typer.Option(False, help="Treat request as mutating for confirmation flow."),
) -> None:
    import json

    state: AppState = ctx.obj
    query: dict[str, Any] | None = json.loads(params) if params else None
    payload: Any | None
    if body and body_file:
        raise typer.BadParameter("Use either --body or --body-file")
    if body_file:
        payload = json.loads(body_file.read_text())
    else:
        payload = json.loads(body) if body else None
    from community_domo_cli.utils import execute_request

    execute_request(
        state,
        method,
        path,
        params=query,
        json_body=payload,
        mutating=mutating,
        description=f"Raw request {method.upper()} {path}",
    )


def run() -> None:
    try:
        app()
    except DomoApiError as err:
        details = {"error": str(err), "status_code": err.status_code, "payload": err.payload}
        emit(details, "json")
        raise typer.Exit(1) from err


if __name__ == "__main__":
    run()
