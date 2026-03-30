from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.output import emit
from community_domo_cli.state import AppState
from community_domo_cli.utils import confirm_mutation, execute_request, load_json_body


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


@app.command("collection-create")
def create_collection(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    """
    Create a datastore + collection in one operation.

    Accepted body shapes:
    1) Collection payload only:
       {"name":"Tasks","schema":{"columns":[...]}, "syncEnabled": true}
       -> datastore name defaults to empty string.

    2) Wrapper payload:
       {
         "datastoreName":"My Datastore",
         "collection":{"name":"Tasks","schema":{"columns":[...]}, "syncEnabled": true}
       }
    """
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("collection-create requires --body or --body-file")

    datastore_name = ""
    collection_payload = json_body

    if isinstance(json_body, dict) and (
        "collection" in json_body or "datastoreName" in json_body or "datastore_name" in json_body
    ):
        datastore_name = str(
            json_body.get("datastoreName") or json_body.get("datastore_name") or ""
        ).strip()
        collection_payload = json_body.get("collection") or {}

    if not isinstance(collection_payload, dict):
        raise typer.BadParameter("collection-create payload must be a JSON object.")
    if not collection_payload.get("name"):
        raise typer.BadParameter(
            "collection-create requires collection name. Provide either top-level name or collection.name."
        )

    if state.dry_run:
        emit(
            {
                "dry_run": True,
                "mutating": True,
                "description": "Create AppDB datastore + collection",
                "steps": [
                    {
                        "method": "POST",
                        "path": "/datastores/v1",
                        "json_body": {"name": datastore_name},
                    },
                    {
                        "method": "POST",
                        "path": "/datastores/v1/{datastoreId}/collections",
                        "json_body": collection_payload,
                    },
                ],
            },
            state.output_format,
        )
        return

    confirm_mutation(state, "Create AppDB datastore + collection")

    datastore_resp = state.client.request("POST", "/datastores/v1", json_body={"name": datastore_name})
    datastore_id = datastore_resp.get("id") if isinstance(datastore_resp, dict) else None
    if not datastore_id:
        raise RuntimeError("Datastore creation response did not include an 'id'.")

    collection_resp = state.client.request(
        "POST",
        f"/datastores/v1/{datastore_id}/collections",
        json_body=collection_payload,
    )

    emit(
        {
            "datastore": datastore_resp,
            "collection": collection_resp,
        },
        state.output_format,
    )
