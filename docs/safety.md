# Safety

`community-domo-cli` intentionally excludes destructive commands.

## Design constraints

- No `DELETE` command surface is exposed.
- Bulk destructive endpoints are excluded.
- Mutating commands require explicit confirmation unless `--yes` is passed.
- `--dry-run` is supported to print a request without sending it.

## What this protects against

- accidental dataset/page/card/fileset deletion
- accidental workflow/dataflow delete operations
- destructive scripts running unattended

## Operational guidance

- Use `--dry-run` in CI before enabling writes.
- Keep a separate token/profile for sandbox environments.
- Use least-privilege tokens where possible.
