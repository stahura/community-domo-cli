from __future__ import annotations

import json

import pytest
import typer

from community_domo_cli.utils import load_json_body


def test_load_json_body_from_string():
    body = load_json_body('{"a": 1}', None)
    assert body == {"a": 1}


def test_load_json_body_rejects_invalid_json_string():
    with pytest.raises(typer.BadParameter) as exc:
        load_json_body("{bad json", None)
    assert "invalid json in --body" in str(exc.value).lower()


def test_load_json_body_from_file(tmp_path):
    file_path = tmp_path / "payload.json"
    file_path.write_text(json.dumps({"ok": True}))
    body = load_json_body(None, file_path)
    assert body == {"ok": True}
