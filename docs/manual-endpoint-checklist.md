# Manual endpoint checklist (real instance)

Use this to smoke-test **every command** the CLI exposes on your branch.  
Replace placeholders before running. Commands assume `community-domo-cli` is on your `PATH` from a venv `pip install -e .` on this repo.

**Auth:** ryuu-session only. You need a successful `domo login` for your host so  
`~/.config/configstore/ryuu/<HOST>.json` exists.

---

## Placeholders (fill these in)


| Placeholder           | What it is                    | How to get one                                            |
| --------------------- | ----------------------------- | --------------------------------------------------------- |
| `INST`                | Instance slug or host         | e.g. `mycompany` or `mycompany.domo.com` (CLI normalizes) |
| `DATASET_ID`          | Dataset / datasource UUID     | From Domo UI URL, or from `datasets list` output          |
| `APPDB_COLLECTION_ID` | AppDB collection UUID         | From `appdb collections`                                  |
| `FILESET_ID`          | Fileset UUID                  | Domo Files / fileset URL or API                           |
| `FILE_ID`             | File UUID inside that fileset | From `filesets file-get` listing or UI                    |
| `PACKAGE_ID`          | Code Engine package UUID      | Code Engine UI or admin                                   |
| `PACKAGE_VERSION`     | Package version string        | e.g. semantic version your package uses                   |
| `WORKFLOW_ID`         | Workflow model UUID           | Workflows UI or API                                       |


**Optional files:** Put JSON bodies in files instead of inline `--body` using `--body-file ./payload.json`.

---

## 0) Prereqs (once per machine)

```bash
npm install -g ryuu
domo login -i INST.domo.com
```

---

## 1) No network / no auth (CLI wiring)

```bash
community-domo-cli --version
community-domo-cli --help
community-domo-cli datasets --help
community-domo-cli --dry-run datasets sql DATASET_ID --body '{"sql":"select 1"}'
```

---

## 2) Config (local only, no Product API)

```bash
community-domo-cli config set-profile --name default --instance INST --make-default
community-domo-cli config list
```

After this you can often omit `--instance` if the profile has it.

---

## 3) `datasets` (read-heavy)

```bash
community-domo-cli --instance INST datasets list --limit 5
community-domo-cli --instance INST datasets schema DATASET_ID
community-domo-cli --instance INST datasets sql DATASET_ID --body '{"sql":"SELECT * FROM main LIMIT 1"}'
```

**You need:** `DATASET_ID` (and SQL your permissions allow).

---

## 4) `appdb`

**Read:**

```bash
community-domo-cli --instance INST appdb collections
community-domo-cli --instance INST appdb collection-get APPDB_COLLECTION_ID
```

**Mutating** — use `--dry-run` first, then real with `--yes` (or answer the prompt):

```bash
community-domo-cli --instance INST --dry-run appdb document-create APPDB_COLLECTION_ID --body '{"content":{"k":"v"}}'
community-domo-cli --instance INST --yes appdb document-create APPDB_COLLECTION_ID --body '{"content":{"k":"v"}}'
```

`collection-create` (creates datastore + collection; mutating):

```bash
community-domo-cli --instance INST --dry-run appdb collection-create --body '{"datastoreName":"Smoke DS","collection":{"name":"SmokeCollection","schema":{"columns":[{"name":"id","type":"STRING"}]},"syncEnabled":false}}'
# Only if you intend to create real infra:
community-domo-cli --instance INST --yes appdb collection-create --body '{"datastoreName":"Smoke DS","collection":{"name":"SmokeCollection","schema":{"columns":[{"name":"id","type":"STRING"}]},"syncEnabled":false}}'
```

**You need:** For reads, an existing `APPDB_COLLECTION_ID`. For creates, a JSON body you are allowed to post (may create billable/owned resources).

---

## 5) `filesets`

```bash
community-domo-cli --instance INST filesets search --limit 10
community-domo-cli --instance INST filesets create --name smoke-fileset --description "smoke"
community-domo-cli --instance INST filesets get FILESET_ID
community-domo-cli --instance INST filesets files-search FILESET_ID --limit 20
community-domo-cli --instance INST filesets file-get FILESET_ID FILE_ID
community-domo-cli --instance INST filesets file-get-by-path FILESET_ID --path asana_dataset_skill.md
community-domo-cli --instance INST filesets download FILESET_ID FILE_ID --output /tmp/domo-file.bin
community-domo-cli --instance INST filesets query FILESET_ID --query "summarize this file" --top-k 3
```

**Upload binary file (multipart form-data):**

```bash
community-domo-cli --instance INST --dry-run filesets upload FILESET_ID --file-path ./README.md --directory-path /
```

**You need:** `FILESET_ID`, `FILE_ID` for metadata/download; write access for upload tests.

---

## 6) `code-engine`

```bash
community-domo-cli --instance INST code-engine get-package PACKAGE_ID
```

**Mutating:**

```bash
community-domo-cli --instance INST --dry-run code-engine create-package --body '{}'
community-domo-cli --instance INST --dry-run code-engine update-version PACKAGE_ID PACKAGE_VERSION --body '{}'
```

**You need:** A real `PACKAGE_ID` you can read; for mutating tests, valid create/update JSON per your org (empty `{}` will likely 400 — dry-run still validates CLI path).

---

## 7) `workflows`

```bash
community-domo-cli --instance INST workflows get WORKFLOW_ID
```

**You need:** `WORKFLOW_ID` you can read.

---

## Command count (mounted groups only)

This branch registers: `config` (2), `datasets` (3), `appdb` (4), `filesets` (9), `code-engine` (3), `workflows` (1) → **22 subcommands**, plus global `--version` / help.

Other modules under `src/community_domo_cli/commands/` (cards, beast_modes, etc.) exist in the tree but are **not** attached to the root CLI until wired in `cli.py`.

---

## What “green” means

- **Sections 1–2:** CLI installs and parses; config writes/read OK.
- **Sections 3–7:** Ryuu auth works; your user can hit those APIs (403/404 = permissions or wrong ID, not necessarily a CLI bug).

Run automated regression anytime:

```bash
python -m pytest
```

