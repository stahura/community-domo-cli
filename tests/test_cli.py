from __future__ import annotations

import json

from typer.testing import CliRunner

from community_domo_cli.cli import app
from community_domo_cli.config import ResolvedConfig
from community_domo_cli.http import DomoApiError


runner = CliRunner()


def test_raw_dry_run_requires_no_network_or_auth():
    result = runner.invoke(
        app,
        [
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
    result = runner.invoke(app, ["datasets", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert "list" in output
    assert "schema" in output
    assert "sql" in output


def test_root_help_includes_all_groups():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    for group in [
        "datasets",
        "appdb",
        "code-engine",
        "workflows",
        "filesets",
        "dataflows",
        "app-studio",
        "cards",
        "pages",
        "users",
        "pdp",
        "domoapps",
        "files",
        "beast-modes",
        "variables",
    ]:
        assert group in output, f"Expected '{group}' in root help output"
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
            "--dry-run",
            "workflows",
            "get",
            "abc123",
        ],
    )
    assert result.exit_code == 0
    assert '"dry_run": true' in result.stdout.lower()


def test_code_engine_help_has_expected_commands():
    result = runner.invoke(app, ["code-engine", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert "get-package" in output
    assert "create-package" in output
    assert "update-version" in output


def test_filesets_help_has_new_commands():
    result = runner.invoke(app, ["filesets", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert "search" in output
    assert "create" in output
    assert "files-search" in output
    assert "file-get-by-path" in output
    assert "query" in output


def test_filesets_upload_dry_run_with_file_path(tmp_path):
    upload_file = tmp_path / "upload.txt"
    upload_file.write_text("hello")
    result = runner.invoke(
        app,
        [
            "--dry-run",
            "filesets",
            "upload",
            "fileset-123",
            "--file-path",
            str(upload_file),
            "--directory-path",
            "/",
        ],
    )
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert '"dry_run": true' in output
    assert '"file_size_bytes": 5' in output
    assert "/files/v1/filesets/fileset-123/files" in output


def test_token_option_is_removed():
    result = runner.invoke(app, ["--token", "abc", "--help"])
    assert result.exit_code != 0
    combined = f"{result.stdout}\n{getattr(result, 'stderr', '')}".lower()
    assert "no such option" in combined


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
    assert "/datastores/v1/{datastoreid}/collections" in output


def test_appdb_collection_create_surfaces_partial_state(monkeypatch):
    import community_domo_cli.cli as cli_module

    class FakeClient:
        def __init__(self, *args, **kwargs):
            self.calls = 0

        def request(self, method, path, **kwargs):
            self.calls += 1
            if self.calls == 1:
                return {"id": "ds-123", "name": "MyDS"}
            raise DomoApiError("Conflict: 409", status_code=409, payload={"message": "bad collection"})

    monkeypatch.setattr(
        cli_module,
        "resolve_config",
        lambda profile, instance: ResolvedConfig(
            profile="default",
            auth_mode="ryuu-session",
            instance="https://acme.domo.com",
            refresh_token="r123",
            source="test",
        ),
    )
    monkeypatch.setattr(cli_module, "DomoClient", FakeClient)

    result = runner.invoke(
        app,
        [
            "--instance",
            "acme",
            "--yes",
            "appdb",
            "collection-create",
            "--body",
            json.dumps({"collection": {"name": "Tasks"}}),
        ],
    )
    assert result.exit_code == 1
    assert isinstance(result.exception, DomoApiError)
    payload = result.exception.payload
    assert isinstance(payload, dict)
    assert payload["datastore"]["id"] == "ds-123"
    assert "recovery_hint" in payload


def test_dataflows_help_has_expected_commands():
    result = runner.invoke(app, ["dataflows", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    for cmd in ["list", "get", "run", "create", "update", "executions", "execution-get"]:
        assert cmd in output, f"Expected '{cmd}' in dataflows help"


def test_app_studio_help_has_expected_commands():
    result = runner.invoke(app, ["app-studio", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    for cmd in [
        "list", "get", "access", "create", "update", "views",
        "view-update", "layout-get", "layout-set", "create-view", "duplicate",
    ]:
        assert cmd in output, f"Expected '{cmd}' in app-studio help"


def test_cards_help_has_expected_commands():
    result = runner.invoke(app, ["cards", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    for cmd in ["list", "get", "create", "update", "access", "share"]:
        assert cmd in output, f"Expected '{cmd}' in cards help"


def test_datasets_help_has_expected_commands():
    result = runner.invoke(app, ["datasets", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    for cmd in ["list", "schema", "sql", "get", "executions"]:
        assert cmd in output, f"Expected '{cmd}' in datasets help"


def test_domoapps_help_has_expected_commands():
    result = runner.invoke(app, ["domoapps", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    for cmd in ["context-create", "card-create"]:
        assert cmd in output, f"Expected '{cmd}' in domoapps help"


def test_files_help_has_expected_commands():
    result = runner.invoke(app, ["files", "--help"])
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert "upload" in output


def test_cards_create_dry_run_with_page_id():
    result = runner.invoke(
        app,
        [
            "--dry-run",
            "cards",
            "create",
            "--page-id",
            "page-123",
            "--body",
            json.dumps({"title": "Test Card"}),
        ],
    )
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert '"dry_run": true' in output
    assert "page-123" in output


def test_domoapps_context_create_dry_run():
    result = runner.invoke(
        app,
        [
            "--dry-run",
            "domoapps",
            "context-create",
            "--body",
            json.dumps({"designId": "abc"}),
        ],
    )
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert '"dry_run": true' in output
    assert '"root_path": true' in output
    assert "/domoapps/apps/v2/contexts" in output


def test_files_upload_dry_run(tmp_path):
    upload_file = tmp_path / "icon.png"
    upload_file.write_bytes(b"\x89PNG\r\n")
    result = runner.invoke(
        app,
        [
            "--dry-run",
            "files",
            "upload",
            "--file-path",
            str(upload_file),
        ],
    )
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert '"dry_run": true' in output
    assert "/data/v1/data-files" in output
    assert '"file_size_bytes": 6' in output


def test_datasets_get_dry_run():
    result = runner.invoke(
        app,
        ["--dry-run", "datasets", "get", "ds-abc123"],
    )
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert '"dry_run": true' in output
    assert "/data/v3/datasources/ds-abc123" in output


def test_datasets_executions_dry_run():
    result = runner.invoke(
        app,
        ["--dry-run", "datasets", "executions", "ds-abc123"],
    )
    assert result.exit_code == 0
    output = result.stdout.lower()
    assert '"dry_run": true' in output
    assert "/data/v3/datasources/ds-abc123/executions" in output
