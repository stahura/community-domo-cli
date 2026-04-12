# community-domo-cli

Unofficial community CLI for Domo Product APIs.

## Agent-first usage

This CLI is intended to be **agent-first** (Cursor/Claude Code/etc.), not primarily a hand-operated human CLI.

For best results, use it together with the Domo skills/rules repository:

- [stahura/domo-ai-vibe-rules](https://github.com/stahura/domo-ai-vibe-rules)

## Credit

Special credit to Bryce Cindrich for assembling and sharing the Domo Product APIs Postman collection, which this project uses as a core source:

- [Domo Product APIs Collection (Postman)](https://www.postman.com/brycewc/domo-product-apis)

This project is not owned, endorsed, or supported by Domo.

## Safety policy

Destructive endpoints are intentionally excluded:

- no `DELETE` commands
- no bulk destructive operations

Mutating commands still require confirmation unless you pass `--yes`.

## Install

PyPI install is not ready yet.

### Option A (recommended): pipx from GitHub

```bash
pipx install "git+https://github.com/stahura/community-domo-cli.git"
```

### Option B (contributors/testing changes): local source

```bash
git clone https://github.com/stahura/community-domo-cli.git
cd community-domo-cli
uv run community-domo-cli --help
```

## Getting started

### 1. Install the Domo CLI (`ryuu`) and authenticate

```bash
npm install -g ryuu
domo login -i yourcompany.domo.com
```

### 2. Run any command

```bash
community-domo-cli datasets list --limit 5
```

If no instance is configured, the CLI will prompt you to pick one interactively:

```
Which Domo instance are you working with?
(Example: if your URL is example.domo.com, just enter 'example')

Instance: yourcompany

> Using yourcompany.domo.com (saved as default profile)
  Make sure you've authenticated: domo login -i yourcompany.domo.com
```

Your choice is saved as the default profile. Subsequent commands just work without extra flags.

### Alternative: set instance via environment variable

Useful for agents, scripts, and CI:

```bash
export DOMO_INSTANCE=yourcompany
community-domo-cli datasets list --limit 5
```

### Alternative: set instance via flag

The `--instance` flag must come **before** the command:

```bash
community-domo-cli --instance yourcompany datasets list --limit 5
```

## Examples

List datasets:

```bash
community-domo-cli datasets list --limit 25
```

Get a single dataset (connector health, status, metadata):

```bash
community-domo-cli datasets get DATASET_ID
```

Get dataset execution history:

```bash
community-domo-cli datasets executions DATASET_ID --limit 5
```

Get dataset schema:

```bash
community-domo-cli datasets schema DATASET_ID
```

Query dataset with SQL:

```bash
community-domo-cli datasets sql DATASET_ID --body '{"sql":"SELECT * FROM main LIMIT 1"}'
```

List dataflows:

```bash
community-domo-cli dataflows list --limit 10
```

Run a dataflow:

```bash
community-domo-cli dataflows run DATAFLOW_ID --yes
```

List App Studio apps:

```bash
community-domo-cli app-studio list
```

Create a card on a page:

```bash
community-domo-cli cards create --page-id PAGE_ID --body-file card.json --yes
```

Upload a file (e.g. icon PNG):

```bash
community-domo-cli files upload --file-path icon.png --yes
```

Dry-run any mutating request:

```bash
community-domo-cli --dry-run appdb document-create COLLECTION_ID --body '{"content":{"k":"v"}}'
```

## Output formats

Global option: `--output json|table|yaml`

## Available command groups and endpoints

### `datasets`
- `datasets list` -> `GET /data/v3/datasources`
- `datasets get` -> `GET /data/v3/datasources/{id}`
- `datasets executions` -> `GET /data/v3/datasources/{id}/executions`
- `datasets schema` -> `GET /query/v1/datasources/{id}/schema/indexed`
- `datasets sql` -> `POST /query/v1/execute/{id}`

### `dataflows`
- `dataflows list` -> `GET /dataprocessing/v2/dataflows`
- `dataflows get` -> `GET /dataprocessing/v2/dataflows/{id}`
- `dataflows create` -> `POST /dataprocessing/v1/dataflows`
- `dataflows update` -> `PUT /dataprocessing/v1/dataflows/{id}`
- `dataflows run` -> `POST /dataprocessing/v1/dataflows/{id}/executions`
- `dataflows executions` -> `GET /dataprocessing/v1/dataflows/{id}/executions`
- `dataflows execution-get` -> `GET /dataprocessing/v1/dataflows/{id}/executions/{execId}`

### `app-studio`
- `app-studio list` -> `GET /content/v1/dataapps`
- `app-studio get` -> `GET /content/v1/dataapps/{id}`
- `app-studio access` -> `GET /content/v1/dataapps/{id}/access`
- `app-studio create` -> `POST /content/v1/dataapps`
- `app-studio update` -> `PUT /content/v1/dataapps/{id}`
- `app-studio views` -> `GET /content/v1/dataapps/{id}/views`
- `app-studio create-view` -> `POST /content/v1/dataapps/{id}/views`
- `app-studio view-update` -> `PUT /content/v1/dataapps/{id}/views/{viewId}`
- `app-studio layout-get` -> `GET /content/v1/dataapps/{id}/views/{viewId}/layout`
- `app-studio layout-set` -> `PUT /content/v1/dataapps/{id}/views/{viewId}/layout`
- `app-studio duplicate` -> `PUT /content/v1/dataapps/{id}/duplicate`

### `cards`
- `cards list` -> `POST /search/v1/query`
- `cards get` -> `GET /content/v1/cards?urns={id}`
- `cards access` -> `GET /content/v1/share/accesslist/badge/{id}`
- `cards create` -> `PUT /content/v3/cards/kpi` (optional `--page-id`)
- `cards update` -> `PUT /content/v3/cards/kpi/{id}` (optional `--page-id`)
- `cards share` -> `POST /content/v1/share`

### `pages`
- `pages list` -> `POST /content/v1/pages/adminsummary`
- `pages get` -> `GET /content/v1/pages/{id}`
- `pages access` -> `GET /content/v1/share/accesslist/page/{id}`
- `pages create` -> `POST /content/v1/pages`
- `pages update` -> `PUT /content/v1/pages/{id}`
- `pages share` -> `POST /content/v1/share`

### `users`
- `users list` -> `GET /identity/v1/users/`
- `users get` -> `GET /identity/v1/users/{id}`
- `users search` -> `POST /identity/v1/users/search`
- `users create` -> `POST /content/v3/users`
- `users update` -> `PATCH /identity/v1/users/{id}`

### `appdb`
- `appdb collections` -> `GET /datastores/v1/collections`
- `appdb collection-get` -> `GET /datastores/v1/collections/{id}`
- `appdb collection-create` -> `POST /datastores/v1` then `POST /datastores/v1/{datastoreId}/collections`
- `appdb document-create` -> `POST /datastores/v1/collections/{collectionId}/documents`

### `code-engine`
- `code-engine get-package` -> `GET /codeengine/v2/packages/{id}?parts=functions`
- `code-engine create-package` -> `POST /codeengine/v2/packages`
- `code-engine update-version` -> `PUT /codeengine/v2/packages/{id}/versions/{version}`

### `workflows`
- `workflows get` -> `GET /workflow/v1/models/{id}?parts=users`

### `filesets`
- `filesets search` -> `POST /files/v1/filesets/search`
- `filesets get` -> `GET /files/v1/filesets/{id}`
- `filesets create` -> `POST /files/v1/filesets`
- `filesets file-get` -> `GET /files/v1/filesets/{filesetId}/files/{fileId}`
- `filesets file-get-by-path` -> `GET /files/v1/filesets/{filesetId}/path`
- `filesets files-search` -> `POST /files/v1/filesets/{filesetId}/files/search`
- `filesets download` -> `GET /files/v1/filesets/{filesetId}/files/{fileId}/download`
- `filesets upload` -> `POST /files/v1/filesets/{id}/files`
- `filesets query` -> `POST /files/v1/filesets/{id}/query`

### `files`
- `files upload` -> `POST /data/v1/data-files`

### `domoapps`
- `domoapps context-create` -> `POST /domoapps/apps/v2/contexts` (root path, not /api)
- `domoapps card-create` -> `POST /domoapps/apps/v2?fullpage=false&pageId={id}` (root path, not /api)

### `pdp`
- `pdp status` -> `GET /query/v2/data-control/{datasetId}`
- `pdp row-list` -> `GET /query/v1/data-control/{datasetId}/filter-groups`
- `pdp row-create` -> `POST /query/v1/data-control/{datasetId}/filter-groups`
- `pdp row-update` -> `PUT /query/v1/data-control/{datasetId}/filter-groups/{policyId}`
- `pdp column-list` -> `GET /query/v2/data-control/{datasetId}/policy-group`
- `pdp column-create` -> `POST /query/v2/data-control/{datasetId}/policy-group`
- `pdp column-update` -> `PUT /query/v2/data-control/{datasetId}/policy-group/{policyId}`
- `pdp enable` -> `PUT /query/v1/data-control/{datasetId}`

## Testing

Run the full suite:

```bash
uv run pytest tests/ -v
```

Test design and coverage notes are documented in `docs/testing.md`.
