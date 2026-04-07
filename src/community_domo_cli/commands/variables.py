from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import typer

from community_domo_cli.output import emit
from community_domo_cli.state import AppState
from community_domo_cli.utils import confirm_mutation, execute_request, load_json_body


app = typer.Typer(help="Card variable controls (no delete commands).")


def _read_card_definition(state: AppState, card_id: str) -> dict[str, Any]:
    """Read the full card definition (used internally by list/create)."""
    return state.client.request(
        "PUT",
        "/content/v3/cards/kpi/definition",
        json_body={"dynamicText": True, "variables": True, "urn": card_id},
    )


@app.command("list")
def list_variables(
    ctx: typer.Context,
    card_id: str = typer.Argument(..., help="Card ID to list variables from."),
) -> None:
    """List all variable controls on a card."""
    state: AppState = ctx.obj
    if state.dry_run:
        emit(
            {
                "dry_run": True,
                "method": "PUT",
                "path": "/content/v3/cards/kpi/definition",
                "json_body": {"dynamicText": True, "variables": True, "urn": card_id},
                "description": f"Read card {card_id} definition and extract variable controls",
            },
            state.output_format,
        )
        return
    card_def = _read_card_definition(state, card_id)
    definition = card_def.get("definition", card_def)
    controls = definition.get("controls", [])
    variables = [c for c in controls if c.get("controlType") == "VARIABLE"]
    emit(variables, state.output_format)


@app.command("create")
def create_variable(
    ctx: typer.Context,
    card_id: str = typer.Argument(..., help="Card ID to add the variable to."),
    body: str | None = typer.Option(None, help="JSON variable control object."),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    """Create a variable on a card.

    Body is a variable control object with controlType, type, name, function,
    values, etc.  The command performs a 3-step flow:
    1. Create the function template (POST /query/v1/functions/template)
    2. Register the variable control (PUT /content/v1/variable/controls)
    3. Save the card with the new control (PUT /content/v3/cards/kpi/{id})
    """
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("create requires --body or --body-file (variable control object)")

    if state.dry_run:
        emit(
            {
                "dry_run": True,
                "steps": [
                    {
                        "step": 1,
                        "method": "POST",
                        "path": "/query/v1/functions/template",
                        "description": "Create variable function template",
                    },
                    {
                        "step": 2,
                        "method": "PUT",
                        "path": "/content/v1/variable/controls",
                        "description": "Register variable control",
                    },
                    {
                        "step": 3,
                        "method": "PUT",
                        "path": f"/content/v3/cards/kpi/{card_id}",
                        "description": f"Save card {card_id} with new variable",
                    },
                ],
                "control": json_body,
            },
            state.output_format,
        )
        return

    confirm_mutation(state, f"Create variable on card {card_id}")

    # Check name uniqueness before creating
    control_name = json_body.get("name", "")
    if control_name:
        conflicts = state.client.request(
            "GET",
            "/query/v1/functions/variables/uniqueName",
            params={"name": control_name},
        )
        if conflicts:
            raise typer.BadParameter(
                f"Variable name '{control_name}' is already in use. Choose a different name."
            )

    # Extract control fields from body
    func = json_body.get("function", {})
    func_name = func.get("name", control_name)
    data_type = func.get("dataType", "string")
    expression = func.get("expression", "''")
    control_type = json_body.get("type", "DROPDOWN")
    values = json_body.get("values", [])
    description = json_body.get("description", "")
    fmt = json_body.get("format", {"type": "default"})

    legacy_id = f"calculation_{uuid.uuid4()}"
    formula_id = f"calculation_{uuid.uuid4()}"

    # Step 1: Create the function template with embedded control
    func_template_body = {
        "name": func_name,
        "formula": expression,
        "status": "VALID",
        "dataType": data_type,
        "persistedOnDataSource": False,
        "isAggregatable": True,
        "bignumber": False,
        "owner": None,
        "nonAggregatedColumns": [],
        "legacyId": legacy_id,
        "variable": True,
        "isCalculation": True,
        "initialPersistedOnDataSource": False,
        "saved": True,
        "query": expression,
        "control": {
            "format": fmt,
            "controlType": "VARIABLE",
            "function": {
                "name": func_name,
                "dataType": data_type,
                "expression": expression,
                "id": -201,
            },
            "saveOverride": True,
            "description": description,
            "values": values,
            "type": control_type,
            "unsaved": True,
            "name": control_name,
            "id": -101,
        },
        "description": description,
        "locked": False,
        "cacheWindow": "non_dynamic",
        "containsAggregation": False,
        "containsAnalytic": False,
        "invalidColumns": [],
        "nonAggregatedExpressions": [],
        "formulaTemplateDependencies": [],
        "columnPositions": [],
        "formulaId": formula_id,
        "formulaDependencies": [],
        "isControlled": False,
        "global": True,
        "unsaved": True,
        "expression": expression,
    }

    func_result = state.client.request(
        "POST",
        "/query/v1/functions/template",
        json_body=func_template_body,
    )
    func_template_id = func_result["id"]

    # Step 2: Register the variable control
    register_control = {
        "format": fmt,
        "controlType": "VARIABLE",
        "function": {
            "name": func_name,
            "dataType": data_type,
            "expression": expression,
            "id": func_template_id,
        },
        "saveOverride": True,
        "description": description,
        "values": values,
        "type": control_type,
        "unsaved": False,
        "name": control_name,
    }

    state.client.request(
        "PUT",
        "/content/v1/variable/controls",
        json_body=[register_control],
    )

    # Step 3: Read card definition and save with new control
    card_def = _read_card_definition(state, card_id)
    definition = card_def.get("definition", card_def)
    subscriptions = definition.get("subscriptions", {})

    # Resolve dataSourceId from columns
    data_source_id = ""
    for col in card_def.get("columns", []):
        sid = col.get("sourceId")
        if sid:
            data_source_id = sid
            break

    # Existing controls: pass as-is with saveOverride
    existing_controls = definition.get("controls", [])
    for ctrl in existing_controls:
        ctrl["saveOverride"] = True

    # New control referencing the registered function
    new_control = {
        "format": fmt,
        "controlType": "VARIABLE",
        "function": {
            "name": func_name,
            "dataType": data_type,
            "expression": expression,
            "id": func_template_id,
        },
        "saveOverride": True,
        "description": description,
        "values": values,
        "type": control_type,
        "unsaved": True,
        "name": control_name,
    }

    update_payload = {
        "definition": {
            "subscriptions": subscriptions,
            "formulas": {"dsUpdated": [], "dsDeleted": [], "card": []},
            "annotations": {"new": [], "modified": [], "deleted": []},
            "conditionalFormats": {"card": [], "datasource": []},
            "controls": existing_controls + [new_control],
            "segments": {"active": [], "create": [], "update": [], "delete": []},
            "charts": definition.get("charts", {}),
            "dynamicTitle": definition.get("dynamicTitle", {}),
            "dynamicDescription": {"text": []},
            "chartVersion": definition.get("chartVersion", "12"),
            "allowTableDrill": definition.get("allowTableDrill", True),
            "inputTable": definition.get("inputTable", False),
            "modified": definition.get("modified"),
            "title": definition.get("dynamicTitle", {}).get("text", [{}])[0].get("text", ""),
            "description": "",
        },
        "dataProvider": {"dataSourceId": data_source_id},
        "variables": True,
        "columns": False,
    }

    result = state.client.request(
        "PUT",
        f"/content/v3/cards/kpi/{card_id}",
        json_body=update_payload,
    )
    emit(result, state.output_format)


@app.command("check-name")
def check_name(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="Variable name to check."),
) -> None:
    """Check if a variable name is already in use."""
    state: AppState = ctx.obj
    execute_request(
        state,
        "GET",
        "/query/v1/functions/variables/uniqueName",
        params={"name": name},
    )


@app.command("validate")
def validate_variable(
    ctx: typer.Context,
    body: str | None = typer.Option(None),
    body_file: Path | None = typer.Option(None, exists=True, dir_okay=False, readable=True),
) -> None:
    """Validate a variable formula against a dataset schema.

    Body must include dataSourceId, columns array, and formulas object.
    The formula entry should have variable: true.
    """
    state: AppState = ctx.obj
    json_body = load_json_body(body, body_file)
    if json_body is None:
        raise typer.BadParameter("validate requires --body or --body-file")
    execute_request(state, "POST", "/query/v1/functions/validateFormulas", json_body=json_body)
