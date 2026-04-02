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

## Why this exists

`community-domo-cli` is currently locked to a small endpoint surface so agents have predictable behavior.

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

Run with:

```bash
community-domo-cli --help
```

### Option B (contributors/testing changes): local source

```bash
git clone https://github.com/stahura/community-domo-cli.git
cd community-domo-cli
python3 -m pip install -e .
```

Run with:

```bash
# recommended in editable mode
community-domo-cli --help

# alternate module form (contributors only)
python3 -m community_domo_cli --help
```

## Auth setup

`ryuu-session` is the default and recommended auth mode.

### 1) Ryuu session mode (`ryuu-session`, default)

Install Domo CLI (`ryuu`) first:

```bash
npm install -g ryuu
```

Authenticate with Domo CLI first:

```bash
domo login -i modocorp.domo.com
```

Then run:

```bash
community-domo-cli --instance modocorp datasets list
```

Or save profile (recommended for non-technical users):

- A "profile" saves your default settings locally so you do not keep typing `--instance`.
- Think of it as "remember my setup on this machine."
- It is stored at `~/.community-domo-cli/config.json`.

```bash
python3 -m community_domo_cli config set-profile \
  --name ryuu \
  --instance modocorp \
  --auth-mode ryuu-session \
  --make-default
```

After saving a default profile, commands are shorter:

```bash
community-domo-cli datasets list
community-domo-cli datasets schema DATASET_ID
```

If you do not want saved settings, skip profile setup and keep using `--instance` on each command.

### 2) Token mode (`token`) - fallback only

Token mode exists as fallback, but session mode is preferred.
API key mode will be revisited and improved later.

```bash
community-domo-cli --auth-mode token --instance modocorp --token YOUR_TOKEN datasets list
```

## Examples

List datasets:

```bash
community-domo-cli --instance modocorp datasets list --limit 25 --offset 0
```

Get dataset schema:

```bash
community-domo-cli --instance modocorp datasets schema DATASET_ID
```

Query dataset with SQL:

```bash
community-domo-cli --instance modocorp datasets sql DATASET_ID --body '{"sql":"SELECT * FROM main LIMIT 1"}'
```

List AppDB collections:

```bash
community-domo-cli --instance modocorp appdb collections
```

Create AppDB collection (creates datastore + collection):

```bash
community-domo-cli --instance modocorp appdb collection-create --body '{"datastoreName":"My AppDB","collection":{"name":"Tasks","schema":{"columns":[{"name":"title","type":"STRING"}]},"syncEnabled":true}}'
```

Get Code Engine package:

```bash
community-domo-cli --instance modocorp code-engine get-package PACKAGE_ID
```

Get workflow:

```bash
community-domo-cli --instance modocorp workflows get WORKFLOW_ID
```

Download fileset file:

```bash
community-domo-cli --instance modocorp filesets download FILESET_ID FILE_ID --output ./download.bin
```

Dry-run mutating request:

```bash
community-domo-cli --instance modocorp --dry-run appdb document-create COLLECTION_ID --body '{"content":{"k":"v"}}'
```

## Output formats

Global option: `--output json|table|yaml`

## Available command groups and endpoints

### `datasets`
- `datasets list` -> `GET /data/v3/datasources`
- `datasets schema` -> `GET /query/v1/datasources/{id}/schema/indexed`
- `datasets sql` -> `POST /query/v1/execute/{id}`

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
- `filesets get` -> `GET /files/v1/filesets/{id}`
- `filesets file-get` -> `GET /files/v1/filesets/{filesetId}/files/{fileId}`
- `filesets upload` -> `POST /files/v1/filesets/{id}/files`
- `filesets download` -> `GET /files/v1/filesets/{filesetId}/files/{fileId}/download`

See full docs in `docs/`.
