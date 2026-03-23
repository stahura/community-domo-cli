from __future__ import annotations

import json

from community_domo_cli import config


def test_resolve_config_prefers_flags(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("default", "acme", "token-from-profile", auth_mode="token", make_default=True)

    resolved = config.resolve_config(
        profile="default",
        instance="https://flag-instance.domo.com",
        developer_token="flag-token",
    )
    assert resolved.instance == "https://flag-instance.domo.com"
    assert resolved.developer_token == "flag-token"


def test_resolve_config_uses_env_then_profile(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("default", "profile-instance", "profile-token", auth_mode="token", make_default=True)

    monkeypatch.setenv("DOMO_INSTANCE", "env-instance")
    monkeypatch.setenv("DOMO_DEVELOPER_TOKEN", "env-token")
    resolved = config.resolve_config(profile=None, instance=None, developer_token=None)
    assert resolved.instance == "https://env-instance.domo.com"
    assert resolved.developer_token == "env-token"


def test_set_profile_persists(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("prod", "myco", "abc123", auth_mode="token", make_default=True)
    payload = json.loads((tmp_path / "config.json").read_text())
    assert payload["default_profile"] == "prod"
    assert payload["profiles"]["prod"]["instance"] == "https://myco.domo.com"


def test_resolve_config_ryuu_session_from_file(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("default", "myco", auth_mode="ryuu-session", make_default=True)

    ryuu_dir = tmp_path / "ryuu"
    ryuu_dir.mkdir(parents=True, exist_ok=True)
    (ryuu_dir / "myco.domo.com.json").write_text(json.dumps({"instance": "myco.domo.com", "refreshToken": "rtok"}))

    resolved = config.resolve_config(profile=None, instance=None, developer_token=None, auth_mode=None)
    assert resolved.auth_mode == "ryuu-session"
    assert resolved.refresh_token == "rtok"
    assert resolved.developer_token is None


def test_resolve_config_ryuu_devtoken_mode(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("default", "myco", auth_mode="ryuu-session", make_default=True)

    ryuu_dir = tmp_path / "ryuu"
    ryuu_dir.mkdir(parents=True, exist_ok=True)
    (ryuu_dir / "myco.domo.com.json").write_text(
        json.dumps({"instance": "myco.domo.com", "refreshToken": "devtoken123", "devToken": True})
    )

    resolved = config.resolve_config(profile=None, instance=None, developer_token=None, auth_mode=None)
    assert resolved.auth_mode == "ryuu-session"
    assert resolved.developer_token == "devtoken123"
    assert resolved.source == "ryuu_dev_token"
