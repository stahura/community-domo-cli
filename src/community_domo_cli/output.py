from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import typer
import yaml
from rich.console import Console
from rich.table import Table


console = Console()


@dataclass
class OutputSettings:
    output_format: str = "json"


def _render_table_from_list(items: list[dict[str, Any]]) -> None:
    if not items:
        console.print("[]")
        return
    keys = sorted({key for row in items for key in row.keys()})
    table = Table(show_header=True, header_style="bold")
    for key in keys:
        table.add_column(key)
    for row in items:
        table.add_row(*[str(row.get(key, "")) for key in keys])
    console.print(table)


def emit(data: Any, output_format: str) -> None:
    if output_format == "json":
        console.print_json(json.dumps(data, default=str))
        return
    if output_format == "yaml":
        console.print(yaml.safe_dump(data, sort_keys=False, allow_unicode=False))
        return
    if output_format == "table":
        if isinstance(data, list) and all(isinstance(item, dict) for item in data):
            _render_table_from_list(data)
            return
        if isinstance(data, dict):
            _render_table_from_list([data])
            return
        console.print(str(data))
        return
    raise typer.BadParameter(f"Unsupported output format: {output_format}")
