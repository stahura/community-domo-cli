# Testing Guide

This repo uses `pytest` for focused behavior tests on CLI routing, config resolution, and HTTP client behavior.

## Run tests

```bash
python3 -m pytest
```

## What each test module covers

- `tests/test_cli.py`
  - Ensures help output works without auth bootstrap.
  - Ensures `--dry-run` works without instance/session.
  - Verifies locked command groups on root help.
  - Verifies token CLI option is removed.
  - Verifies AppDB `collection-create` dry-run shape.
  - Verifies AppDB partial-state errors include datastore details when step 2 fails.

- `tests/test_config.py`
  - Verifies profile persistence and instance normalization.
  - Verifies ryuu login file resolution for refresh-token and dev-token modes.
  - Verifies legacy token profiles are rejected with a clear migration error.
  - Verifies malformed config JSON emits a clear `ValueError`.

- `tests/test_http.py`
  - Verifies JSON response handling.
  - Verifies API error translation to `DomoApiError`.
  - Verifies ryuu SID exchange flow and header behavior.

- `tests/test_utils.py`
  - Verifies JSON body parsing from inline string and file.
  - Verifies malformed JSON becomes `typer.BadParameter`.

- `tests/test_packaging.py`
  - Verifies installed console script target uses `community_domo_cli.cli:run`.

## Why this layout

- CLI tests stay at command/flag behavior level.
- Config and HTTP tests are unit-style and isolated by monkeypatch/mocks.
- Packaging test prevents regression where installed command bypasses `run()` error handling.
