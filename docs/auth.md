# Auth

`community-domo-cli` supports one authentication mode:

- `ryuu-session`

Environment-variable auth is intentionally not supported.

## ryuu-session mode (default)

Uses existing `domo login` credentials from the Domo Apps CLI (`ryuu`).

Required:

- instance (`--instance`)
- existing login file from `domo login -i <instance>.domo.com`

Session source path:

- `~/.config/configstore/ryuu/<instance>.json`

Behavior:

- if `devToken=true` in ryuu login file, CLI uses `X-DOMO-Developer-Token`
- otherwise CLI uses refresh token -> access token -> SID exchange and sends `X-Domo-Authentication`

## Resolution order

For each command:

1. CLI flags
2. selected profile from local config file

Local config path:

- `~/.community-domo-cli/config.json`

## Profile commands

Create/update profile:

```bash
community-domo-cli config set-profile \
  --name default \
  --instance mycompany \
  --make-default
```

List profiles:

```bash
community-domo-cli config list
```
