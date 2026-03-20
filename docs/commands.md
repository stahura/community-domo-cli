# Commands

Global options:

- `--instance`
- `--token`
- `--profile`
- `--output json|table|yaml`
- `--dry-run`
- `--yes`

## users

- `users list`
- `users get <user_id>`
- `users search --body/--body-file`
- `users create --body/--body-file`
- `users update <user_id> --body/--body-file`

## datasets

- `datasets list`
- `datasets get <dataset_id>`
- `datasets query <dataset_id> --body/--body-file`
- `datasets create-stream --body/--body-file`
- `datasets run-stream <stream_id> [--body/--body-file]`
- `datasets update-properties <dataset_id> --body/--body-file`
- `datasets update-owner <dataset_id> --body/--body-file`

## dataflows

- `dataflows list`
- `dataflows get <dataflow_id>`
- `dataflows run <dataflow_id> [--body/--body-file]`
- `dataflows executions <dataflow_id>`
- `dataflows execution-get <dataflow_id> <execution_id>`
- `dataflows create --body/--body-file`
- `dataflows update <dataflow_id> --body/--body-file`

## workflows

- `workflows list`
- `workflows get <workflow_id>`
- `workflows run <trigger_id> [--body/--body-file]`
- `workflows executions [--model-id --status --trigger-types]`
- `workflows execution-get <execution_id>`
- `workflows triggers <workflow_id>`
- `workflows create --body/--body-file`
- `workflows update <workflow_id> --body/--body-file`

## pdp

- `pdp status <dataset_id>`
- `pdp row-list <dataset_id>`
- `pdp row-create <dataset_id> --body/--body-file`
- `pdp row-update <dataset_id> <policy_id> --body/--body-file`
- `pdp column-list <dataset_id>`
- `pdp column-create <dataset_id> --body/--body-file`
- `pdp column-update <dataset_id> <policy_id> --body/--body-file`
- `pdp enable <dataset_id> --enabled true|false`

## appdb

- `appdb collections`
- `appdb collection-get <collection_id>`
- `appdb documents <collection_id>`
- `appdb document-get <collection_id> <document_id>`
- `appdb document-create <collection_id> --body/--body-file`
- `appdb document-update <collection_id> <document_id> --body/--body-file`

## filesets

- `filesets list [--body/--body-file]`
- `filesets get <fileset_id>`
- `filesets files <fileset_id> [--body/--body-file]`
- `filesets file-get <fileset_id> <file_id>`
- `filesets download <fileset_id> <file_id> --output <path>`
- `filesets create --body/--body-file`
- `filesets upload <fileset_id> --body/--body-file`

## pages

- `pages list`
- `pages get <page_id>`
- `pages access <page_id>`
- `pages create --body/--body-file`
- `pages update <page_id> --body/--body-file`
- `pages share --body/--body-file`

## app-studio

- `app-studio list`
- `app-studio get <app_id>`
- `app-studio access <app_id>`
- `app-studio create-view <app_id> --body/--body-file`
- `app-studio duplicate <app_id>`

## cards

- `cards list --body/--body-file`
- `cards get <card_id>`
- `cards access <card_id>`
- `cards create --body/--body-file`
- `cards update <card_id> --body/--body-file`
- `cards share --body/--body-file`

## raw

Low-level pass-through request command:

```bash
community-domo-cli raw POST /workflow/v2/models --body-file payload.json --mutating
```
