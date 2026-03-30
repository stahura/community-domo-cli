# Commands

Global options:

- `--instance`
- `--token`
- `--auth-mode ryuu-session|token` (default: `ryuu-session`)
- `--profile`
- `--output json|table|yaml`
- `--dry-run`
- `--yes`

## datasets

- `datasets list [--limit --offset --include-hidden --order-by]`
- `datasets schema <dataset_id> [--include-hidden true|false]`
- `datasets sql <dataset_id> --body/--body-file`

## workflows

- `workflows get <workflow_id>`

## appdb

- `appdb collections`
- `appdb collection-get <collection_id>`
- `appdb collection-create --body/--body-file`
- `appdb document-create <collection_id> --body/--body-file`

## filesets

- `filesets get <fileset_id>`
- `filesets file-get <fileset_id> <file_id>`
- `filesets download <fileset_id> <file_id> --output <path>`
- `filesets upload <fileset_id> --body/--body-file`

## code-engine

- `code-engine get-package <package_id>`
- `code-engine create-package --body/--body-file`
- `code-engine update-version <package_id> <version> --body/--body-file`
