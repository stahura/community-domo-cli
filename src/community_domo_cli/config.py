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
    try:
        return json.loads(login_file.read_text())
    except json.JSONDecodeError as err:
        raise ValueError(f"Invalid JSON in ryuu login file: {login_file}") from err
    except OSError as err:
        raise ValueError(f"Unable to read ryuu login file: {login_file}") from err


def ensure_config_file() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(json.dumps({"default_profile": "default", "profiles": {}}, indent=2))


def load_config() -> dict[str, Any]:
    ensure_config_file()
    try:
        raw = CONFIG_FILE.read_text().strip()
    except OSError as err:
        raise ValueError(f"Unable to read config file: {CONFIG_FILE}") from err
    if not raw:
        return {"default_profile": "default", "profiles": {}}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as err:
        raise ValueError(f"Invalid JSON in config file: {CONFIG_FILE}") from err
    data.setdefault("default_profile", "default")
    data.setdefault("profiles", {})
    return data


def save_config(config: dict[str, Any]) -> None:
    ensure_config_file()
    CONFIG_FILE.write_text(json.dumps(config, indent=2, sort_keys=True))


def set_profile(
    name: str,
    instance: str,
    *,
    make_default: bool = False,
) -> None:
    config = load_config()
    profiles = config.setdefault("profiles", {})
    profiles[name] = {
        "instance": _normalize_instance(instance),
        "auth_mode": "ryuu-session",
    }
    if make_default:
        config["default_profile"] = name
    save_config(config)


def list_profiles() -> dict[str, Any]:
    return load_config().get("profiles", {})


def get_recent_instances() -> list[str]:
    config = load_config()
    return config.get("recent_instances", [])


def add_recent_instance(instance: str) -> None:
    normalized = _normalize_instance(instance)
    hostname = _instance_hostname(normalized)
    config = load_config()
    recent = config.get("recent_instances", [])
    # Move to front if already present, otherwise prepend
    if hostname in recent:
        recent.remove(hostname)
    recent.insert(0, hostname)
    # Keep at most 20 entries
    config["recent_instances"] = recent[:20]
    save_config(config)


def resolve_config(
    profile: str | None,
    instance: str | None,
) -> ResolvedConfig:
    cfg = load_config()
    resolved_profile = profile or cfg.get("default_profile") or "default"
    profile_data = cfg.get("profiles", {}).get(resolved_profile, {})
    stored_auth_mode = str(profile_data.get("auth_mode") or "ryuu-session").strip()
    if stored_auth_mode and stored_auth_mode != "ryuu-session":
        raise ValueError(
            "Token auth mode is no longer supported. "
            "Re-save this profile with `community-domo-cli config set-profile`."
        )

    env_instance = os.environ.get("DOMO_INSTANCE", "").strip()
    resolved_instance = _normalize_instance(instance or env_instance or profile_data.get("instance", ""))

    if not resolved_instance:
        raise ValueError(
            "Missing instance. Fix with any of:\n"
            "  1. Run the CLI without arguments to pick an instance interactively\n"
            "  2. Set DOMO_INSTANCE env var:  export DOMO_INSTANCE=yourcompany\n"
            "  3. Pass --instance flag (before the command):  community-domo-cli --instance yourcompany datasets list\n"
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
            auth_mode="ryuu-session",
            instance=resolved_instance,
            developer_token=refresh_token,
            source="ryuu_dev_token",
        )

    return ResolvedConfig(
        profile=resolved_profile,
        auth_mode="ryuu-session",
        instance=resolved_instance,
        refresh_token=refresh_token,
        source="ryuu_refresh_token",
    )
