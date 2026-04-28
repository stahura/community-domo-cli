from __future__ import annotations

from pathlib import Path

import typer

from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body


app = typer.Typer(help="DataSets and Streams endpoints (no delete commands).")


@app.command("list")
def list_datasets(
    ctx: typer.Context,
    limit: int = typer.Option(50, min=1, max=500),
    offset: int = typer.Option(0, min=0),
    include_hidden: bool = typer.Option(True),
    order_by: str = typer.Option("createdAt"),
) -> None:
    state: AppState = ctx.obj
    params = {
        "limit": limit,
        "offset": offset,
        "includeHidden": str(include_hidden).lower(),
        "orderBy": order_by,
        "part": "core,permission,status,pdp,rowcolcount,certification,sharecount,alertcount,dataprovider,features,impactcounts,functions,cryo,warnings,pharos",
    }
    execute_request(state, "GET", "/data/v3/datasources", params=params)


@app.command("schema")
def get_schema(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    include_hidden: bool = typer.Option(True),
) -> None:
    state: AppState = ctx.obj
    params = {"includeHidden": str(include_hidden).lower()}
    execute_request(state, "GET", f"/query/v1/datasources/{dataset_id}/schema/indexed", params=params)


@app.command("get")
def get_dataset(ctx: typer.Context, dataset_id: str = typer.Argument(...)) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/data/v3/datasources/{dataset_id}")


@app.command("executions")
def list_executions(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    limit: int = typer.Option(5, min=1, max=100),
) -> None:
    state: AppState = ctx.obj
    params = {"limit": limit}
    execute_request(state, "GET", f"/data/v3/datasources/{dataset_id}/executions", params=params)


@app.command("search")
def search_datasets(
    ctx: typer.Context,
    name: str = typer.Option(..., help="Wildcard name filter, e.g. 'Sales' matches any dataset containing 'Sales'"),
    count: int = typer.Option(100, min=1, max=500),
    offset: int = typer.Option(0, min=0),
) -> None:
    state: AppState = ctx.obj
    body = {
        "entities": ["DATASET"],
        "filters": [
            {
                "field": "name_sort",
                "filterType": "wildcard",
                "query": f"*{name}*",
            }
        ],
        "combineResults": True,
        "query": "*",
        "count": count,
        "offset": offset,
        "sort": {
            "isRelevance": False,
            "fieldSorts": [{"field": "create_date", "sortOrder": "DESC"}],
        },
    }
    execute_request(state, "POST", "/data/ui/v3/datasources/search", json_body=body)


@app.command("sql")
def query_with_sql(
    ctx: typer.Context,
    dataset_id: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("sql requires --body or --body-file")
    execute_request(state, "POST", f"/query/v1/execute/{dataset_id}", json_body=json_body)
