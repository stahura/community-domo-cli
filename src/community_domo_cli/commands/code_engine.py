from __future__ import annotations

from pathlib import Path
from typing import Any

import typer

from community_domo_cli.output import emit
from community_domo_cli.state import AppState
from community_domo_cli.utils import execute_request, load_json_body, require_runtime_config


app = typer.Typer(help="Code Engine package endpoints.")


def _strip_thumbnails(data: Any) -> Any:
    """Recursively remove base64-encoded thumbnail fields that bloat output without useful information."""
    if isinstance(data, dict):
        return {k: _strip_thumbnails(v) for k, v in data.items() if k != "thumbnail"}
    if isinstance(data, list):
        return [_strip_thumbnails(item) for item in data]
    return data


@app.command("list-packages")
def list_packages(
    ctx: typer.Context,
    owned_by_id: str | None = typer.Option(None, "--owned-by-id", help="Filter by owner ID."),
) -> None:
    """List all Code Engine packages."""
    state: AppState = ctx.obj
    params = {"ownedById": owned_by_id} if owned_by_id else None
    execute_request(state, "GET", "/codeengine/v2/packages", params=params, transform=_strip_thumbnails)


@app.command("search-packages")
def search_packages(
    ctx: typer.Context,
    query: str = typer.Option("*", help="Free-text search; use '*' for all packages."),
    owned_by_id: str | None = typer.Option(
        None,
        "--owned-by-id",
        help="Filter by owner user ID (e.g. '27' for DomoSupport/system packages).",
    ),
    owned_by_type: str = typer.Option(
        "USER",
        "--owned-by-type",
        help="Owner entity type paired with --owned-by-id (USER or GROUP).",
    ),
    availability: str | None = typer.Option(
        None,
        "--availability",
        help="Filter by availability: GLOBAL, PRIVATE, or ACCOUNT.",
    ),
    language: str | None = typer.Option(
        None,
        "--language",
        help="Filter by package language: JAVASCRIPT, PYTHON, etc.",
    ),
    count: int = typer.Option(100, min=1, max=500),
    offset: int = typer.Option(0, min=0),
    sort_field: str = typer.Option("lastModified", help="Sort field (lastModified, createDate, name)."),
    sort_order: str = typer.Option("DESC", help="Sort order (ASC or DESC)."),
) -> None:
    """Search Code Engine packages by owner, availability, language, or free-text query.

    Uses the product search endpoint, which supports facet-based filtering the
    list-packages endpoint does not. Owner filtering is the primary reason to
    prefer this over list-packages when you only want system/DomoSupport packages.
    """
    state: AppState = ctx.obj
    filters: list[dict[str, str]] = []
    if owned_by_id:
        filters.append(
            {
                "facetType": "user",
                "filterType": "term",
                "field": "owned_by_id",
                "value": f"{owned_by_id}:{owned_by_type.upper()}",
            }
        )
    if availability:
        filters.append(
            {
                "facetType": "SearchFacetValue",
                "filterType": "term",
                "field": "availability",
                "value": availability.upper(),
            }
        )
    if language:
        filters.append(
            {
                "facetType": "SearchFacetValue",
                "filterType": "term",
                "field": "package_language",
                "value": language.upper(),
            }
        )
    body = {
        "query": query,
        "entityList": [["package"]],
        "count": count,
        "offset": offset,
        "sort": {
            "isRelevance": True,
            "fieldSorts": [{"field": sort_field, "sortOrder": sort_order.upper()}],
        },
        "filters": filters,
        "useEntities": True,
        "combineResults": True,
        "facetValueLimit": 1000,
        "hideSearchObjects": False,
        "state": "facet",
    }
    execute_request(state, "POST", "/search/v1/query", json_body=body, transform=_strip_thumbnails)


@app.command("get-package")
def get_package(
    ctx: typer.Context,
    package_id: str = typer.Argument(...),
) -> None:
    state: AppState = ctx.obj
    execute_request(state, "GET", f"/codeengine/v2/packages/{package_id}", params={"parts": "functions"}, transform=_strip_thumbnails)


@app.command("get-function-signature")
def get_function_signature(
    ctx: typer.Context,
    package_id: str = typer.Argument(..., help="Package UUID."),
    function_name: str = typer.Argument(..., help="Exact function name."),
    version: str = typer.Option("latest", help="Package version (default: latest)."),
) -> None:
    """Get inputs and outputs for a single Code Engine function (lightweight)."""
    state: AppState = ctx.obj
    if state.dry_run:
        emit(
            {"dry_run": True, "method": "GET", "path": f"/codeengine/v2/packages/{package_id}/versions/{version}"},
            state.output_format,
        )
        return
    require_runtime_config(state)
    data = state.client.request(
        "GET",
        f"/codeengine/v2/packages/{package_id}/versions/{version}",
        params={"parts": "functions"},
    )
    functions = (data or {}).get("functions", [])
    match = next((f for f in functions if f.get("name") == function_name), None)
    if match is None:
        emit({"error": f"Function '{function_name}' not found in package {package_id}"}, state.output_format)
        return
    emit(
        {
            "packageId": package_id,
            "packageName": (data or {}).get("name"),
            "version": (data or {}).get("version"),
            "functionName": match.get("name"),
            "displayName": match.get("displayName"),
            "description": match.get("description"),
            "inputs": match.get("inputs", []),
            "output": match.get("output"),
        },
        state.output_format,
    )


@app.command("create-package")
def create_package(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create-package requires --body or --body-file")
    execute_request(
        state,
        "POST",
        "/codeengine/v2/packages",
        json_body=json_body,
        mutating=True,
        description="Create Code Engine package",
    )


@app.command("update-version")
def update_version(
    ctx: typer.Context,
    package_id: str = typer.Argument(...),
    version: str = typer.Argument(...),
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("update-version requires --body or --body-file")
    execute_request(
        state,
        "PUT",
        f"/codeengine/v2/packages/{package_id}/versions/{version}",
        json_body=json_body,
        mutating=True,
        description=f"Update Code Engine package version {package_id}:{version}",
    )
