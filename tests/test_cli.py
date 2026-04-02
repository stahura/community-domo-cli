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
            "datasets",
            "sql",
            "123",
            "--body",
            json.dumps({"sql": "select 1"}),
        ],
    )
    assert result.exit_code == 0
    assert '"dry_run": true' in result.stdout.lower()


def test_datasets_help_includes_list_schema_sql():
    result = runner.invoke(app, ["--instance", "acme", "--token", "tok", "datasets", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert "list" in output
    assert "schema" in output
    assert "sql" in output


def test_root_help_only_includes_locked_groups():
    result = runner.invoke(app, ["--instance", "acme", "--token", "tok", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert "datasets" in output
    assert "appdb" in output
    assert "code-engine" in output
    assert "workflows" in output
    assert "filesets" in output
    assert "users" not in output
    assert "dataflows" not in output
    assert "raw" not in output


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
            "--auth-mode",
            "token",
            "--make-default",
        ],
    )
    assert save.exit_code == 0

    listed = runner.invoke(app, ["config", "list"])
    assert listed.exit_code == 0
    assert "default" in listed.stdout


def test_raw_dry_run_with_ryuu_session_mode(tmp_path, monkeypatch):
    from community_domo_cli import config

    monkeypatch.setattr(config, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(config, "CONFIG_FILE", tmp_path / "config.json")
    monkeypatch.setattr(config, "RYUU_LOGIN_DIR", tmp_path / "ryuu")
    config.ensure_config_file()
    (tmp_path / "ryuu").mkdir(parents=True, exist_ok=True)
    (tmp_path / "ryuu" / "acme.domo.com.json").write_text(
        json.dumps({"instance": "acme.domo.com", "refreshToken": "r123"})
    )

    result = runner.invoke(
        app,
        [
            "--auth-mode",
            "ryuu-session",
            "--instance",
            "acme",
            "--dry-run",
            "workflows",
            "get",
            "abc123",
        ],
    )
    assert result.exit_code == 0
    assert '"dry_run": true' in result.stdout.lower()


def test_code_engine_help_has_expected_commands():
    result = runner.invoke(app, ["--instance", "acme", "--token", "tok", "code-engine", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert "get-package" in output
    assert "create-package" in output
    assert "update-version" in output


def test_appdb_help_has_collection_create():
    result = runner.invoke(
        app, ["--instance", "acme", "--auth-mode", "token", "--token", "tok", "appdb", "--help"]
    )
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert "collections" in output
    assert "collection-get" in output
    assert "collection-create" in output
    assert "document-create" in output


def test_appdb_collection_create_requires_body():
    result = runner.invoke(
        app, ["--instance", "acme", "--auth-mode", "token", "--token", "tok", "appdb", "collection-create"]
    )
    assert result.exit_code != 0
    combined = f"{result.stdout}\n{getattr(result, 'stderr', '')}".lower()
    assert "collection-create requires --body or --body-file" in combined


def test_appdb_collection_create_dry_run():
    body = {
        "datastoreName": "Test Store",
        "collection": {
            "name": "Tasks",
            "schema": {"columns": [{"name": "title", "type": "STRING"}]},
            "syncEnabled": True,
        },
    }
    result = runner.invoke(
        app,
        [
            "--instance",
            "acme",
            "--auth-mode",
            "token",
            "--token",
            "tok",
            "--dry-run",
            "appdb",
            "collection-create",
            "--body",
            json.dumps(body),
        ],
    )
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert '"dry_run": true' in output
    assert "/datastores/v1" in output
    assert "/datastores/v1/{datastoreid}/collections" in output
