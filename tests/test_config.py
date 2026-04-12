from __future__ import annotations

import json

import pytest

from community_domo_cli import config


def test_resolve_config_prefers_instance_flag(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("default", "acme", make_default=True)
    ryuu_dir = tmp_path / "ryuu"
    ryuu_dir.mkdir(parents=True, exist_ok=True)
    (ryuu_dir / "flag-instance.domo.com.json").write_text(
        json.dumps({"instance": "flag-instance.domo.com", "refreshToken": "flag-refresh"})
    )

    resolved = config.resolve_config(profile="default", instance="https://flag-instance.domo.com")
    assert resolved.instance == "https://flag-instance.domo.com"
    assert resolved.refresh_token == "flag-refresh"


def test_resolve_config_uses_profile_when_no_flags(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("default", "profile-instance", make_default=True)
    ryuu_dir = tmp_path / "ryuu"
    ryuu_dir.mkdir(parents=True, exist_ok=True)
    (ryuu_dir / "profile-instance.domo.com.json").write_text(
        json.dumps({"instance": "profile-instance.domo.com", "refreshToken": "profile-refresh"})
    )

    resolved = config.resolve_config(profile=None, instance=None)
    assert resolved.instance == "https://profile-instance.domo.com"
    assert resolved.refresh_token == "profile-refresh"


def test_set_profile_persists(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("prod", "myco", make_default=True)
    payload = json.loads((tmp_path / "config.json").read_text())
    assert payload["default_profile"] == "prod"
    assert payload["profiles"]["prod"]["instance"] == "https://myco.domo.com"
    assert payload["profiles"]["prod"]["auth_mode"] == "ryuu-session"


def test_resolve_config_ryuu_session_from_file(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("default", "myco", make_default=True)

    ryuu_dir = tmp_path / "ryuu"
    ryuu_dir.mkdir(parents=True, exist_ok=True)
    (ryuu_dir / "myco.domo.com.json").write_text(json.dumps({"instance": "myco.domo.com", "refreshToken": "rtok"}))

    resolved = config.resolve_config(profile=None, instance=None)
    assert resolved.auth_mode == "ryuu-session"
    assert resolved.refresh_token == "rtok"
    assert resolved.developer_token is None


def test_resolve_config_ryuu_devtoken_mode(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    config.set_profile("default", "myco", make_default=True)

    ryuu_dir = tmp_path / "ryuu"
    ryuu_dir.mkdir(parents=True, exist_ok=True)
    (ryuu_dir / "myco.domo.com.json").write_text(
        json.dumps({"instance": "myco.domo.com", "refreshToken": "devtoken123", "devToken": True})
    )

    resolved = config.resolve_config(profile=None, instance=None)
    assert resolved.auth_mode == "ryuu-session"
    assert resolved.developer_token == "devtoken123"
    assert resolved.source == "ryuu_dev_token"


def test_resolve_config_rejects_legacy_token_profile(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    payload = {"default_profile": "legacy", "profiles": {"legacy": {"instance": "https://acme.domo.com", "auth_mode": "token"}}}
    (tmp_path / "config.json").write_text(json.dumps(payload))

    with pytest.raises(ValueError) as exc:
        config.resolve_config(profile=None, instance=None)
    assert "no longer supported" in str(exc.value).lower()


def test_load_config_invalid_json_returns_clear_error(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    (tmp_path / "config.json").write_text("{bad json")
    with pytest.raises(ValueError) as exc:
        config.load_config()
    assert "invalid json in config file" in str(exc.value).lower()


def test_resolve_config_uses_domo_instance_env_var(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    monkeypatch.setenv("DOMO_INSTANCE", "envco")
    config.ensure_config_file()
    ryuu_dir = tmp_path / "ryuu"
    ryuu_dir.mkdir(parents=True, exist_ok=True)
    (ryuu_dir / "envco.domo.com.json").write_text(
        json.dumps({"instance": "envco.domo.com", "refreshToken": "env-refresh"})
    )

    resolved = config.resolve_config(profile=None, instance=None)
    assert resolved.instance == "https://envco.domo.com"
    assert resolved.refresh_token == "env-refresh"


def test_resolve_config_flag_overrides_env_var(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    monkeypatch.setenv("DOMO_INSTANCE", "envco")
    config.ensure_config_file()
    ryuu_dir = tmp_path / "ryuu"
    ryuu_dir.mkdir(parents=True, exist_ok=True)
    (ryuu_dir / "flagco.domo.com.json").write_text(
        json.dumps({"instance": "flagco.domo.com", "refreshToken": "flag-refresh"})
    )

    resolved = config.resolve_config(profile=None, instance="flagco")
    assert resolved.instance == "https://flagco.domo.com"
    assert resolved.refresh_token == "flag-refresh"


def test_recent_instances_stored_and_retrieved(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    config.ensure_config_file()

    assert config.get_recent_instances() == []
    config.add_recent_instance("acme")
    config.add_recent_instance("modocorp")
    recent = config.get_recent_instances()
    assert recent == ["modocorp.domo.com", "acme.domo.com"]


def test_recent_instances_deduplicates_and_moves_to_front(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    config.ensure_config_file()

    config.add_recent_instance("acme")
    config.add_recent_instance("modocorp")
    config.add_recent_instance("acme")
    recent = config.get_recent_instances()
    assert recent == ["acme.domo.com", "modocorp.domo.com"]
