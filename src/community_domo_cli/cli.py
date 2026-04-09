from __future__ import annotations

import typer
from rich.console import Console

from community_domo_cli import __version__
from community_domo_cli.commands import (
    app_studio,
    appdb,
    audit,
    beast_modes,
    cards,
    code_engine,
    credits,
    dataflows,
    datasets,
    filesets,
    pages,
    pdp,
    streams,
    users,
    variables,
    workflows,
)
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

app.add_typer(app_studio.app, name="app-studio")
app.add_typer(appdb.app, name="appdb")
app.add_typer(audit.app, name="audit")
app.add_typer(beast_modes.app, name="beast-modes")
app.add_typer(cards.app, name="cards")
app.add_typer(code_engine.app, name="code-engine")
app.add_typer(credits.app, name="credits")
app.add_typer(dataflows.app, name="dataflows")
app.add_typer(datasets.app, name="datasets")
app.add_typer(filesets.app, name="filesets")
app.add_typer(pages.app, name="pages")
app.add_typer(pdp.app, name="pdp")
app.add_typer(streams.app, name="streams")
app.add_typer(users.app, name="users")
app.add_typer(variables.app, name="variables")
app.add_typer(workflows.app, name="workflows")


@app.callback()
def main(
    ctx: typer.Context,
    instance: str | None = typer.Option(None, help="Domo instance host or URL."),
    token: str | None = typer.Option(None, help="Domo developer token (fallback mode)."),
    auth_mode: str | None = typer.Option(None, help="Auth mode: ryuu-session (default) or token."),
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
        resolved = resolve_config(profile, instance, token, auth_mode=auth_mode)
    except ValueError as err:
        raise typer.BadParameter(str(err)) from err

    client = DomoClient(
        instance=resolved.instance,
        auth_mode=resolved.auth_mode,
        developer_token=resolved.developer_token,
        refresh_token=resolved.refresh_token,
    )
    ctx.obj = AppState(client=client, output_format=output, dry_run=dry_run, assume_yes=yes)


@config_app.command("set-profile")
def set_profile_command(
    name: str = typer.Option("default", help="Profile name."),
    instance: str = typer.Option(..., help="Instance host, e.g. myco or myco.domo.com"),
    token: str | None = typer.Option(None, help="Developer token (required for token auth mode)"),
    auth_mode: str = typer.Option("ryuu-session", help="Auth mode for this profile: ryuu-session or token"),
    make_default: bool = typer.Option(False, help="Set this profile as default"),
) -> None:
    set_profile(
        name=name,
        instance=instance,
        developer_token=token,
        auth_mode=auth_mode,
        make_default=make_default,
    )
    emit(
        {"saved_profile": name, "default": make_default, "auth_mode": auth_mode, "config_file": str(CONFIG_FILE)},
        "json",
    )


@config_app.command("list")
def list_profiles_command() -> None:
    emit({"config_file": str(CONFIG_FILE), "profiles": list_profiles()}, "json")


def run() -> None:
    try:
        app()
    except DomoApiError as err:
        details = {"error": str(err), "status_code": err.status_code, "payload": err.payload}
        emit(details, "json")
        raise typer.Exit(1) from err


if __name__ == "__main__":
    run()
