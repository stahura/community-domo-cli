# Auth

`community-domo-cli` supports two authentication modes:

- `token` (default)
- `ryuu-session`

## token mode

- instance (`--instance` or `DOMO_INSTANCE`)
- developer token (`--token` or `DOMO_DEVELOPER_TOKEN`)

Header used:

- `X-DOMO-Developer-Token`

## ryuu-session mode

Uses existing `domo login` credentials from the Domo Apps CLI (`ryuu`).

Required:

- instance (`--instance` or `DOMO_INSTANCE`)
- auth mode (`--auth-mode ryuu-session` or `DOMO_AUTH_MODE=ryuu-session`)
- existing login file from `domo login -i <instance>.domo.com`

Session source path:

- `~/.config/configstore/ryuu/<instance>.json`

Behavior:

- if `devToken=true` in ryuu login file, CLI uses `X-DOMO-Developer-Token`
- otherwise CLI uses refresh token -> access token -> SID exchange and sends `X-Domo-Authentication`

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
  --auth-mode token \
  --token <TOKEN> \
  --make-default
```

Create/update ryuu-session profile:

```bash
community-domo-cli config set-profile \
  --name my-ryuu \
  --instance mycompany \
  --auth-mode ryuu-session \
  --make-default
```

List profiles:

```bash
community-domo-cli config list
```
