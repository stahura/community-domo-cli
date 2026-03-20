# Auth

`community-domo-cli` uses Domo Product API developer token auth.

## Required

- instance (`--instance` or `DOMO_INSTANCE`)
- developer token (`--token` or `DOMO_DEVELOPER_TOKEN`)

## Resolution order

For each command:

1. CLI flags
2. environment variables
3. selected profile from local config file

Local config path:

- `~/.community-domo-cli/config.json`

## Profile commands

Create/update profile:

```bash
community-domo-cli config set-profile \
  --name default \
  --instance mycompany \
  --token <TOKEN> \
  --make-default
```

List profiles:

```bash
community-domo-cli config list
```
