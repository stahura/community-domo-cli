from __future__ import annotations

from pathlib import Path


def test_console_script_uses_run_wrapper():
    pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
    text = pyproject.read_text()
    assert 'community-domo-cli = "community_domo_cli.cli:run"' in text
