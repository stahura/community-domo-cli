## Review Follow-Ups

These are intentionally tracked but not implemented in this pass.

- **#3 Fileset binary upload**
  - Current `filesets upload` command sends JSON only.
  - Remaining work: support multipart form-data upload with `file` and `createFileRequest`.
  - File: `src/community_domo_cli/commands/filesets.py`

- **#5 Variable create flow hardening**
  - Prior review flagged brittleness in variable creation flow contracts and uniqueness checks.
  - Current command surface in this branch does not expose `variables` commands.
  - If variable commands are reintroduced, validate endpoint response contract and id-shape assumptions before merge.
