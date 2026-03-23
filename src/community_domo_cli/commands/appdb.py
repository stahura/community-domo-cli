from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="AppDB endpoints (no delete commands).")


@app.command("collections")
def list_collections(ctx: typer.Context) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", "/datastores/v1/collections")


@app.command("collection-get")
def get_collection(ctx: typer.Context, collection_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/datastores/v1/collections/{collection_id}")


@app.command("document-create")
def create_document(
    ctx: typer.Context,
    collection_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("document-create requires --body or --body-file")
    execute_request(
        state,
        "POST",
        f"/datastores/v1/collections/{collection_id}/documents",
        json_body=json_body,
        mutating=True,
        description=f"Create AppDB document in {collection_id}",
    )
