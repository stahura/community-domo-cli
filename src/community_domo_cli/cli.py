from __future__ import annotations

import sys

import typer
from rich.console import Console

from community_domo_cli import __version__
from community_domo_cli.commands import (
    app_studio,
    appdb,
    beast_modes,
    cards,
    code_engine,
    dataflows,
    datasets,
    domoapps,
    files,
    filesets,
    pages,
    pdp,
    queues,
    users,
    variables,
    workflows,
)
from community_domo_cli.config import (
    CONFIG_FILE,
    add_recent_instance,
    get_recent_instances,
    list_profiles,
    resolve_config,
    set_profile,
)
from community_domo_cli.http import DomoApiError, DomoClient
from community_domo_cli.output import emit
from community_domo_cli.state import AppState


console = Console()


def _prompt_instance() -> str | None:
    """Show interactive instance picker. Returns instance name or None."""
    recent = get_recent_instances()

    console.print()
    console.print("[bold]Which Domo instance are you working with?[/bold]")

    if recent:
        console.print()
        for i, inst in enumerate(recent, 1):
            console.print(f"  [cyan]{i}[/cyan]. {inst}")
        console.print()
        console.print("Enter a number to pick a recent instance, or type a new instance name.")
        console.print("[dim](Example: if your URL is example.domo.com, just enter 'example')[/dim]")
        console.print()
        choice = typer.prompt("Instance", default=recent[0])
        try:
            idx = int(choice)
            if 1 <= idx <= len(recent):
                return recent[idx - 1]
        except ValueError:
            pass
        return choice.strip() or None
    else:
        console.print("[dim](Example: if your URL is example.domo.com, just enter 'example')[/dim]")
        console.print()
        choice = typer.prompt("Instance")
        return choice.strip() or None


app = typer.Typer(
    invoke_without_command=True,
    help=(
        "Unofficial community CLI for Domo Product APIs.\n"
        "Not owned, supported, or endorsed by Domo."
    ),
)
config_app = typer.Typer(help="Manage local CLI profiles.")
app.add_typer(config_app, name="config")

app.add_typer(datasets.app, name="datasets")
app.add_typer(appdb.app, name="appdb")
app.add_typer(filesets.app, name="filesets")
app.add_typer(code_engine.app, name="code-engine")
app.add_typer(workflows.app, name="workflows")
app.add_typer(queues.app, name="queues")
app.add_typer(dataflows.app, name="dataflows")
app.add_typer(app_studio.app, name="app-studio")
app.add_typer(cards.app, name="cards")
app.add_typer(pages.app, name="pages")
app.add_typer(users.app, name="users")
app.add_typer(pdp.app, name="pdp")
app.add_typer(domoapps.app, name="domoapps")
app.add_typer(files.app, name="files")
app.add_typer(beast_modes.app, name="beast-modes")
app.add_typer(variables.app, name="variables")


@app.callback()
def main(
    ctx: typer.Context,
    instance: str | None = typer.Option(None, help="Domo instance host or URL."),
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

    # Click enables resilient parsing while building help output. Skip bootstrap then.
    if ctx.resilient_parsing:
        return

    # Let users inspect command help without requiring configured auth/session.
    if "--help" in ctx.args or "-h" in ctx.args:
        return

    if "--help" in sys.argv[1:] or "-h" in sys.argv[1:]:
        return

    # Dry-run emits request metadata only; skip auth/session bootstrap entirely.
    if dry_run:
        ctx.obj = AppState(
            client=DomoClient(instance="https://placeholder.domo.com", auth_mode="ryuu-session"),
            output_format=output,
            dry_run=True,
            assume_yes=yes,
        )
        return

    if ctx.invoked_subcommand is None:
        console.print(ctx.get_help())
        raise typer.Exit(0)

    try:
        resolved = resolve_config(profile, instance)
    except ValueError as err:
        err_msg = str(err)
        # Interactive instance picker when no instance is configured and terminal is available.
        if "Missing instance" in err_msg and sys.stdin.isatty():
            picked = _prompt_instance()
            if picked:
                add_recent_instance(picked)
                set_profile(name="default", instance=picked, make_default=True)
                host = picked if "." in picked else f"{picked}.domo.com"
                console.print()
                console.print(f"[green]>[/green] Using [bold]{host}[/bold] (saved as default profile)")
                console.print(f"[dim]  Make sure you've authenticated:[/dim] domo login -i {host}")
                console.print()
                try:
                    resolved = resolve_config(profile, picked)
                except ValueError as retry_err:
                    raise typer.BadParameter(str(retry_err)) from retry_err
            else:
                raise typer.BadParameter(err_msg) from err
        elif ctx.invoked_subcommand:
            # Help rendering for subcommands still enters this callback in tests/Click parsing.
            # Preserve the error, but defer raising until command execution.
            ctx.obj = AppState(
                client=DomoClient(instance="", auth_mode="ryuu-session"),
                output_format=output,
                dry_run=dry_run,
                assume_yes=yes,
                config_error=str(err),
            )
            return
        else:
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
    make_default: bool = typer.Option(False, help="Set this profile as default"),
) -> None:
    set_profile(
        name=name,
        instance=instance,
        make_default=make_default,
    )
    emit(
        {"saved_profile": name, "default": make_default, "auth_mode": "ryuu-session", "config_file": str(CONFIG_FILE)},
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
        # Avoid Python printing exception context/traceback on stderr for API failures.
        sys.exit(1)


if __name__ == "__main__":
    run()
