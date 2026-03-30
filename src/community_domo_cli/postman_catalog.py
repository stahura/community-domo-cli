from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Endpoint:
    name: str
    method: str
    path: str
    group: str


# Curated MVP endpoints. This is intentionally small and human-reviewed.
MVP_ENDPOINTS: tuple[Endpoint, ...] = (
    Endpoint("users_list", "GET", "/identity/v1/users/", "users"),
    Endpoint("datasets_list", "GET", "/data/v3/datasources", "datasets"),
    Endpoint("dataflows_list", "GET", "/dataprocessing/v2/dataflows", "dataflows"),
    Endpoint("workflows_list", "GET", "/workflow/v1/models", "workflows"),
    Endpoint("appdb_collections", "GET", "/datastores/v1/collections", "appdb"),
    Endpoint("appdb_datastore_create", "POST", "/datastores/v1", "appdb"),
    Endpoint("appdb_collection_create", "POST", "/datastores/v1/{datastoreId}/collections", "appdb"),
    Endpoint("filesets_search", "POST", "/files/v1/filesets/search", "filesets"),
    Endpoint("pages_adminsummary", "POST", "/content/v1/pages/adminsummary", "pages"),
    Endpoint("appstudio_list", "GET", "/content/v1/dataapps", "app-studio"),
    Endpoint("cards_search", "POST", "/search/v1/query", "cards"),
)
