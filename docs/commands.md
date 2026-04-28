# Commands

Global options:

- `--instance`
- `--profile`
- `--output json|table|yaml`
- `--dry-run`
- `--yes`

## datasets

- `datasets list [--limit --offset --include-hidden --order-by]`
- `datasets schema <dataset_id> [--include-hidden true|false]`
- `datasets sql <dataset_id> --body/--body-file`

## workflows

- `workflows list [--limit --offset]`
- `workflows get <workflow_id>`
- `workflows create --name <name> [--description] [--version]`
- `workflows update-definition <workflow_id> <version> --body/--body-file` (version: integer or semver, auto-converts to semver for API)
- `workflows get-definition <workflow_id> <version>`
- `workflows validate --body/--body-file`
- `workflows validate-dataset-query <workflow_id> <version> --dataset <dataset_id> --query <sql>`
- `workflows create-form <workflow_id> <version> --body/--body-file`
- `workflows get-form <form_id>`
- `workflows list-instances <workflow_id> [--limit --offset]`
- `workflows instance-get <workflow_id> <instance_id>`
- `workflows list-triggers [--workflow-id <workflow_id>]`
- `workflows create-trigger --body/--body-file`

## appdb

- `appdb collections`
- `appdb collection-get <collection_id>`
- `appdb collection-create --body/--body-file`
- `appdb document-create <collection_id> --body/--body-file`

## filesets

- `filesets search [--name --limit --offset]`
- `filesets get <fileset_id>`
- `filesets create --name <name> [--description]`
- `filesets files-search <fileset_id> [--directory-path --immediate-children --limit --next-token --name]`
- `filesets file-get <fileset_id> <file_id>`
- `filesets file-get-by-path <fileset_id> --path <path>`
- `filesets download <fileset_id> <file_id> --output <path>`
- `filesets upload <fileset_id> --file-path <path> [--directory-path]`
- `filesets query <fileset_id> --query <text> [--directory-path --top-k]`

## code-engine

- `code-engine list-packages`
- `code-engine get-package <package_id>`
- `code-engine get-function-signature <package_id> <function_name>`
- `code-engine create-package --body/--body-file`
- `code-engine update-version <package_id> <version> --body/--body-file`

## queues

- `queues list`
- `queues create --body/--body-file`

## users

- `users list [--limit --offset]`
- `users get <user_id>`
- `users search --query <text>`
- `users list-groups`
- `users create --body/--body-file`
- `users update <user_id> --body/--body-file`
