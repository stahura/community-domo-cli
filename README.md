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

`community-domo-cli` gives you a scriptable command line for common Product API workflows:

- create and update users
- inspect and mutate PDP policies (without delete operations)
- create/query/manage datasets and streams
- run and inspect dataflows
- run and inspect workflows
- work with AppDB, FileSets, Pages, App Studio, and Cards

## Safety policy

Destructive endpoints are intentionally excluded:

- no `DELETE` commands
- no bulk destructive operations

Mutating commands still require confirmation unless you pass `--yes`.

## Install

```bash
pip install community-domo-cli
```

Or for isolated installs:

```bash
pipx install community-domo-cli
```

## Auth setup

Auth uses Product API developer token and instance:

- header: `X-DOMO-Developer-Token`
- base URL: `https://<instance>.domo.com`

You can pass credentials directly on each command, use env vars, or save local profiles:

```bash
community-domo-cli config set-profile \
  --name default \
  --instance your-instance \
  --token your-developer-token \
  --make-default
```

Environment variables:

- `DOMO_INSTANCE`
- `DOMO_DEVELOPER_TOKEN`
- `DOMO_PROFILE`

## Examples

List users:

```bash
community-domo-cli users list
```

Create user:

```bash
community-domo-cli users create --body-file payloads/user-create.json
```

Get PDP status:

```bash
community-domo-cli pdp status 12345678
```

Create row PDP policy:

```bash
community-domo-cli pdp row-create 12345678 --body-file payloads/pdp-row-create.json
```

Create stream + dataset:

```bash
community-domo-cli datasets create-stream --body-file payloads/stream-create.json
```

Run dataflow:

```bash
community-domo-cli dataflows run 9 --body-file payloads/dataflow-run.json
```

Run workflow trigger:

```bash
community-domo-cli workflows run 2f3c... --body-file payloads/workflow-run.json
```

Dry-run any mutating request:

```bash
community-domo-cli --dry-run workflows create --body-file payloads/workflow-create.json
```

## Output formats

Global option: `--output json|table|yaml`

## Command groups

- `users`
- `datasets`
- `dataflows`
- `workflows`
- `pdp`
- `appdb`
- `filesets`
- `pages`
- `app-studio`
- `cards`
- `raw` (escape hatch)

See full docs in `docs/`.
