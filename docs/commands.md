# Commands

Global options:

- `--instance`
- `--token`
- `--auth-mode ryuu-session|token` (default: `ryuu-session`)
- `--profile`
- `--output json|table|yaml`
- `--dry-run`
- `--yes`

## app-studio

- `app-studio list [--include-hidden --include-authoring]`
- `app-studio get <app_id>`
- `app-studio access <app_id>`
- `app-studio create-view <app_id> --body/--body-file`
- `app-studio duplicate <app_id> --body/--body-file`

## appdb

- `appdb collections`
- `appdb collection-get <collection_id>`
- `appdb collection-create --body/--body-file`
- `appdb document-create <collection_id> --body/--body-file`

## audit

Activity log via the internal user-audits API. Supports server-side filtering by object type,
event type, and date range (ISO date or epoch-ms).

Useful `--object-type` / `--event-type` combinations:
`CARD/VIEWED`, `PAGE/VIEWED`, `DATA_SOURCE/VIEWED`,
`BEAST_MODE_FORMULA` (no event type), `CODEENGINE_PACKAGE/VIEWED`,
`USER/LOGGEDIN`, `USER/LOGGEDIN_SSO`

- `audit events [--object-type --event-type --start --end --limit --offset]`

## beast-modes

- `beast-modes list [--body/--body-file]`
- `beast-modes get <beast_mode_id>`
- `beast-modes validate --body/--body-file`
- `beast-modes create --body/--body-file`
- `beast-modes update <beast_mode_id> --body/--body-file`
- `beast-modes usage <beast_mode_id>`

## cards

- `cards list --body/--body-file`
- `cards get <card_id>`
- `cards datasources <card_id>` — datasets powering a card (card→dataset lineage)
- `cards access <card_id> [--expand-users]`
- `cards definition <card_id>`
- `cards create --body/--body-file`
- `cards update <card_id> --body/--body-file`
- `cards share --body/--body-file [--send-email]`

## code-engine

- `code-engine get-package <package_id>`
- `code-engine create-package --body/--body-file`
- `code-engine update-version <package_id> <version> --body/--body-file`

## credits

Credit consumption by month and credit type. Granularity is monthly.
For cross-instance reporting, run once per instance using `--instance` and `--token`.

- `credits usage --start YYYY-MM-DD [--end YYYY-MM-DD]`

## dataflows

- `dataflows list [--limit --offset --order-by]`
- `dataflows get <dataflow_id>`
- `dataflows executions <dataflow_id> [--limit --offset]`
- `dataflows execution-get <dataflow_id> <execution_id>`
- `dataflows run <dataflow_id> [--body/--body-file]`
- `dataflows create --body/--body-file`
- `dataflows update <dataflow_id> --body/--body-file`

## datasets

- `datasets list [--limit --offset --include-hidden --order-by]`
- `datasets schema <dataset_id> [--include-hidden]`
- `datasets sql <dataset_id> --body/--body-file`

## filesets

- `filesets get <fileset_id>`
- `filesets file-get <fileset_id> <file_id>`
- `filesets download <fileset_id> <file_id> --output <path>`
- `filesets upload <fileset_id> --body/--body-file`

## pages

- `pages list [--limit --skip]`
- `pages get <page_id>`
- `pages access <page_id> [--expand-users]`
- `pages create --body/--body-file`
- `pages update <page_id> --body/--body-file`
- `pages share --body/--body-file [--send-email]`

## pdp

- `pdp status <dataset_id>`
- `pdp row-list <dataset_id>`
- `pdp row-create <dataset_id> --body/--body-file`
- `pdp row-update <dataset_id> <policy_id> --body/--body-file`
- `pdp column-list <dataset_id>`
- `pdp column-create <dataset_id> --body/--body-file`
- `pdp column-update <dataset_id> <policy_id> --body/--body-file`
- `pdp enable <dataset_id> --body/--body-file`

## streams

Dataset schedule and execution health (useful for monitoring refresh failures).

Key response fields: `scheduleExpression`, `advancedScheduleJson`, `updateMethod`,
`scheduleState`, `lastExecution.currentState`, `lastExecution.endedAt`,
`lastSuccessfulExecution.endedAt`

- `streams list [--limit --offset]`
- `streams get <stream_id>`

## users

- `users list [--limit --offset --include-deleted]`
- `users get <user_id>`
- `users search --body/--body-file`
- `users create --body/--body-file [--send-invite]`
- `users update <user_id> --body/--body-file`

## variables

- `variables list <card_id>`
- `variables get <variable_id>`
- `variables check-name <card_id> --body/--body-file`
- `variables validate --body/--body-file`
- `variables create <card_id> --body/--body-file`

## workflows

- `workflows get <workflow_id>`
- `workflows versions <workflow_id>`
- `workflows version-get <workflow_id> <version>` — includes `savedJson` with dataset references for lineage mapping
