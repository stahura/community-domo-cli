from __future__ import annotations

import json

from typer.testing import CliRunner

from community_domo_cli.cli import app


runner = CliRunner()


def test_raw_dry_run_requires_no_network():
    result = runner.invoke(
        app,
        [
            "--instance",
            "acme",
            "--token",
            "tok",
            "--dry-run",
            "raw",
            "POST",
            "/workflow/v2/models",
            "--body",
            json.dumps({"name": "x"}),
            "--mutating",
        ],
    )
    assert result.exit_code == 0
    assert '"dry_run": true' in result.stdout.lower()


def test_no_delete_commands_for_users():
    result = runner.invoke(app, ["--instance", "acme", "--token", "tok", "users", "--help"])
    assert result.exit_code == 0
    assert "│ delete" not in result.stdout.lower()


def test_config_set_profile_and_list(tmp_path, monkeypatch):
    from community_domo_cli import config

    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")

    save = runner.invoke(
        app,
        [
            "config",
            "set-profile",
            "--name",
            "default",
            "--instance",
            "acme",
            "--token",
            "tok",
            "--make-default",
        ],
    )
    assert save.exit_code == 0

    listed = runner.invoke(app, ["config", "list"])
    assert listed.exit_code == 0
    assert "default" in listed.stdout
