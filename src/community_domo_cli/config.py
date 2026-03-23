from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


CONFIG_DIR = Path.home() / ".community-domo-cli"
CONFIG_FILE = CONFIG_DIR / "config.json"
RYUU_LOGIN_DIR = Path.home() / ".config" / "configstore" / "ryuu"


@dataclass
class Profile:
    name: str
    instance: str
    developer_token: str


@dataclass
class ResolvedConfig:
    profile: str
    auth_mode: str
    instance: str
    developer_token: str | None = None
    refresh_token: str | None = None
    source: str | None = None


def _normalize_instance(instance: str) -> str:
    value = instance.strip()
    if not value:
        return value
    if value.startswith("http://") or value.startswith("https://"):
        return value
    if value.endswith(".domo.com"):
        return f"https://{value}"
    return f"https://{value}.domo.com"


def _instance_hostname(instance: str) -> str:
    parsed = urlparse(instance if "://" in instance else f"https://{instance}")
    return parsed.netloc or parsed.path


def _read_ryuu_login(instance: str) -> dict[str, Any]:
    host = _instance_hostname(instance)
    login_file = RYUU_LOGIN_DIR / f"{host}.json"
    if not login_file.exists():
        raise ValueError(
            f"Missing ryuu login for {host}. Expected {login_file}. Run `domo login -i {host}` first."
        )
    data = json.loads(login_file.read_text())
    return data


def ensure_config_file() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(json.dumps({"default_profile": "default", "profiles": {}}, indent=2))


def load_config() -> dict[str, Any]:
    ensure_config_file()
    raw = CONFIG_FILE.read_text().strip()
    if not raw:
        return {"default_profile": "default", "profiles": {}}
    data = json.loads(raw)
    data.setdefault("default_profile", "default")
    data.setdefault("profiles", {})
    return data


def save_config(config: dict[str, Any]) -> None:
    ensure_config_file()
    CONFIG_FILE.write_text(json.dumps(config, indent=2, sort_keys=True))


def set_profile(
    name: str,
    instance: str,
    developer_token: str | None = None,
    *,
    auth_mode: str = "token",
    make_default: bool = False,
) -> None:
    if auth_mode not in {"token", "ryuu-session"}:
        raise ValueError("auth_mode must be one of: token, ryuu-session")
    if auth_mode == "token" and not (developer_token or "").strip():
        raise ValueError("token auth mode requires a developer token")
    config = load_config()
    profiles = config.setdefault("profiles", {})
    profiles[name] = {
        "instance": _normalize_instance(instance),
        "auth_mode": auth_mode,
        "developer_token": (developer_token or "").strip(),
    }
    if make_default:
        config["default_profile"] = name
    save_config(config)


def list_profiles() -> dict[str, Any]:
    return load_config().get("profiles", {})


def resolve_config(
    profile: str | None,
    instance: str | None,
    developer_token: str | None,
    auth_mode: str | None = None,
) -> ResolvedConfig:
    env_profile = os.getenv("DOMO_PROFILE")
    env_instance = os.getenv("DOMO_INSTANCE")
    env_token = os.getenv("DOMO_DEVELOPER_TOKEN")
    env_auth_mode = os.getenv("DOMO_AUTH_MODE")

    cfg = load_config()
    resolved_profile = profile or env_profile or cfg.get("default_profile") or "default"
    profile_data = cfg.get("profiles", {}).get(resolved_profile, {})
    resolved_auth_mode = (auth_mode or env_auth_mode or profile_data.get("auth_mode") or "token").strip()

    resolved_instance = _normalize_instance(instance or env_instance or profile_data.get("instance", ""))
    resolved_token = (developer_token or env_token or profile_data.get("developer_token", "")).strip()

    if not resolved_instance:
        raise ValueError(
            "Missing instance. Set --instance, DOMO_INSTANCE, or run `community-domo-cli config set-profile`."
        )
    if resolved_auth_mode not in {"token", "ryuu-session"}:
        raise ValueError("Invalid auth mode. Use token or ryuu-session.")

    if resolved_auth_mode == "token":
        if not resolved_token:
            raise ValueError(
                "Missing developer token. Set --token, DOMO_DEVELOPER_TOKEN, or run `community-domo-cli config set-profile`."
            )
        return ResolvedConfig(
            profile=resolved_profile,
            auth_mode=resolved_auth_mode,
            instance=resolved_instance,
            developer_token=resolved_token,
            source="developer_token",
        )

    # ryuu-session mode
    login_data = _read_ryuu_login(resolved_instance)
    refresh_token = str(login_data.get("refreshToken", "")).strip()
    if not refresh_token:
        raise ValueError("ryuu-session login file is missing refreshToken. Run `domo login` again.")

    dev_token_mode = bool(login_data.get("devToken"))
    if dev_token_mode:
        return ResolvedConfig(
            profile=resolved_profile,
            auth_mode=resolved_auth_mode,
            instance=resolved_instance,
            developer_token=refresh_token,
            source="ryuu_dev_token",
        )

    return ResolvedConfig(
        profile=resolved_profile,
        auth_mode=resolved_auth_mode,
        instance=resolved_instance,
        refresh_token=refresh_token,
        source="ryuu_refresh_token",
    )
