# Live smoke report (local run)

**Instance used:** `modocorp`  
**CLI:** editable install from this repo’s `.venv`  
**Date:** 2026-04-09

## Summary

| Area | Command | Result |
|------|---------|--------|
| Global | `--version`, `--help` | **Pass** |
| Config | `config list` | **Pass** |
| datasets | `list`, `schema`, `sql (SELECT * FROM main LIMIT 1)` | **Pass** |
| appdb | `collections`, `collection-get` | **Pass** |
| appdb mutating | `document-create --dry-run`, `collection-create --dry-run` | **Pass** |
| filesets | `search`, `get`, `files-search`, `file-get`, `file-get-by-path`, `query`, `download` | **Pass** |
| filesets mutating | `create --dry-run`, `upload --dry-run` | **Pass** |
| filesets mutating (real) | `upload --yes --file-path <tmp>` + verify by path | **Pass** |
| code-engine | `get-package` | **Pass** |
| code-engine mutating | `create-package --dry-run`, `update-version --dry-run` | **Pass** |
| workflows | `get` | **Pass** |

## Notes

- Dataset SQL in this environment requires table syntax (`FROM main`) for the provided dataset.
- File download follows redirects correctly and produced `4582` bytes for the known markdown file.
- Real upload created and verified file id `7ba77576-b802-4be6-b939-7f7a969a8741`.
