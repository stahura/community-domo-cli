from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


CONFIG_DIR = Path.home() / ".community-domo-cli"
CONFIG_FILE = CONFIG_DIR / "config.json"


@dataclass
class Profile:
    name: str
    instance: str
    developer_token: str


@dataclass
class ResolvedConfig:
    profile: str
    instance: str
    developer_token: str


def _normalize_instance(instance: str) -> str:
    value = instance.strip()
    if not value:
        return value
    if value.startswith("http://") or value.startswith("https://"):
        return value
    if value.endswith(".domo.com"):
        return f"https://{value}"
    return f"https://{value}.domo.com"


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


def set_profile(name: str, instance: str, developer_token: str, make_default: bool = False) -> None:
    config = load_config()
    profiles = config.setdefault("profiles", {})
    profiles[name] = {
        "instance": _normalize_instance(instance),
        "developer_token": developer_token.strip(),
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
) -> ResolvedConfig:
    env_profile = os.getenv("DOMO_PROFILE")
    env_instance = os.getenv("DOMO_INSTANCE")
    env_token = os.getenv("DOMO_DEVELOPER_TOKEN")

    cfg = load_config()
    resolved_profile = profile or env_profile or cfg.get("default_profile") or "default"
    profile_data = cfg.get("profiles", {}).get(resolved_profile, {})

    resolved_instance = _normalize_instance(instance or env_instance or profile_data.get("instance", ""))
    resolved_token = (developer_token or env_token or profile_data.get("developer_token", "")).strip()

    if not resolved_instance:
        raise ValueError(
            "Missing instance. Set --instance, DOMO_INSTANCE, or run `community-domo-cli config set-profile`."
        )
    if not resolved_token:
        raise ValueError(
            "Missing developer token. Set --token, DOMO_DEVELOPER_TOKEN, or run `community-domo-cli config set-profile`."
        )

    return ResolvedConfig(
        profile=resolved_profile,
        instance=resolved_instance,
        developer_token=resolved_token,
    )
