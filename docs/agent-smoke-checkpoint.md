# Agent smoke checkpoint (machine-readable)

**Purpose:** Stable IDs and one-line commands for manual or scripted regression against a **live** Domo instance. Extend this file when new command groups ship.

**Rules for agents**

- Auth is **ryuu-session** only. Require `domo login -i <instance>.domo.com` on the runner before API calls.
- Prefer **`pip install -e .` in a venv** so `community-domo-cli` matches the repo branch under test.
- **Do not** commit secrets. IDs below are resource identifiers, not credentials.

---

## Environment (fill / verify per run)

```yaml
instance_slug: modocorp
# Resolved host: https://modocorp.domo.com — must match a file under:
#   ~/.config/configstore/ryuu/<host>.json
cli_binary: community-domo-cli
```

---

## Resource IDs (modocorp — validated together on one smoke run)

```yaml
dataset_id: b1508706-2597-4d5a-9828-0c55921ea9f8
appdb_collection_id: ba194a7d-7077-45f2-9e30-3a2b3ece65f0
fileset_id: 6551f344-41e8-485f-8484-a2fbe52fd108
file_id: 363fb207-9a8d-4b05-aed4-9494f4696000
code_engine_package_id: d8213971-1f0d-44e4-9c9f-b3266edb8390
code_engine_version: "1.1.0"
workflow_id: d1373fa7-9df8-45d3-80ba-f931dda169b4
```

---

## One-liners (copy — replace `community-domo-cli` if using `python -m`)

Read-only / safe:

```bash
community-domo-cli --version
community-domo-cli --instance modocorp datasets list --limit 2
community-domo-cli --instance modocorp datasets schema b1508706-2597-4d5a-9828-0c55921ea9f8
community-domo-cli --instance modocorp datasets sql b1508706-2597-4d5a-9828-0c55921ea9f8 --body '{"sql":"SELECT * FROM main LIMIT 1"}'
community-domo-cli --instance modocorp appdb collections
community-domo-cli --instance modocorp appdb collection-get ba194a7d-7077-45f2-9e30-3a2b3ece65f0
community-domo-cli --instance modocorp filesets search --limit 10
community-domo-cli --instance modocorp filesets files-search 6551f344-41e8-485f-8484-a2fbe52fd108 --limit 10
community-domo-cli --instance modocorp filesets get 6551f344-41e8-485f-8484-a2fbe52fd108
community-domo-cli --instance modocorp filesets file-get 6551f344-41e8-485f-8484-a2fbe52fd108 363fb207-9a8d-4b05-aed4-9494f4696000
community-domo-cli --instance modocorp filesets file-get-by-path 6551f344-41e8-485f-8484-a2fbe52fd108 --path asana_dataset_skill.md
community-domo-cli --instance modocorp filesets download 6551f344-41e8-485f-8484-a2fbe52fd108 363fb207-9a8d-4b05-aed4-9494f4696000 --output /tmp/domo-file.bin
community-domo-cli --instance modocorp filesets query 6551f344-41e8-485f-8484-a2fbe52fd108 --query "summarize this file" --top-k 3
community-domo-cli --instance modocorp code-engine get-package d8213971-1f0d-44e4-9c9f-b3266edb8390
community-domo-cli --instance modocorp workflows get d1373fa7-9df8-45d3-80ba-f931dda169b4
community-domo-cli config list
```

Mutating — use `--dry-run` first; real execution only when intended:

```bash
community-domo-cli --instance modocorp --dry-run appdb document-create ba194a7d-7077-45f2-9e30-3a2b3ece65f0 --body '{"content":{}}'
community-domo-cli --instance modocorp --dry-run appdb collection-create --body '{"datastoreName":"_agent_smoke","collection":{"name":"_agent_smoke","schema":{"columns":[]}}}'
community-domo-cli --instance modocorp --dry-run filesets create --name _agent_smoke_fileset --description "smoke only"
community-domo-cli --instance modocorp --dry-run filesets upload 6551f344-41e8-485f-8484-a2fbe52fd108 --file-path ./README.md --directory-path /
community-domo-cli --instance modocorp --dry-run code-engine create-package --body '{}'
community-domo-cli --instance modocorp --dry-run code-engine update-version d8213971-1f0d-44e4-9c9f-b3266edb8390 1.1.0 --body '{}'
```

---

## Notes for query / upload semantics

- **Dataset SQL:** Domo’s executor typically needs a table; use `FROM main` (e.g. `SELECT * FROM main LIMIT 1`). Plain `SELECT 1` may return 400 for some datasets.
- **Filesets upload:** Uses multipart form-data with `file` and `createFileRequest`.
- **Filesets download:** Requires HTTP client **redirect following** (302 → blob). Fixed in `DomoClient.download` as of the branch that contains `follow_redirects=True`.

---

## Automated regression (no network)

```bash
python -m pytest
```
