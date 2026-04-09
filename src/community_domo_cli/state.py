from __future__ import annotations

from dataclasses import dataclass

from community_domo_cli.http import DomoClient


@dataclass
class AppState:
    client: DomoClient
    output_format: str
    dry_run: bool
    assume_yes: bool
    config_error: str | None = None
