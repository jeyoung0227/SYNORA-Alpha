"""Prepare a bounded project objective for a native Codex Goal."""

import argparse
import json
import re
import sys
from pathlib import Path

from check_acceptance import read_baseline
from check_lifecycle import assess_work, read_work_state


SECRET_MARKER = re.compile(
    r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----|(?:gh[pousr]_|github_pat_|sk-ant-|sk-proj-)[A-Za-z0-9_-]{10,}"
)


def required_text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonempty string.")
    return value.strip()


def bullet_list(record, key):
    values = record.get(key)
    if not isinstance(values, list) or not values or any(
        not isinstance(value, str) or not value.strip() for value in values
    ):
        raise ValueError(f"{key} must list nonempty strings.")
    return "\n".join(f"- {value.strip()}" for value in values)


def prepare_goal(project, agreement):
    if not isinstance(agreement, dict):
        raise ValueError("The agreement must be a JSON object.")
    current = read_work_state(project)
    if current is not None and "pause" in current:
        raise ValueError("The project pause is still in force. Reconcile the existing Goal before preparing another.")
    mode = agreement.get("mode", 2)
    if type(mode) is not int or mode not in (1, 2, 3):
        raise ValueError("mode must be 1, 2, or 3.")
    kind = agreement.get("goal_kind")
    if kind not in (None, "product", "setup", "exploration"):
        raise ValueError("goal_kind must be product, setup, or exploration.")
    product_fields = {"product", "acceptance_digest", "requirement_ids"}.intersection(agreement)
    if product_fields and kind in ("setup", "exploration"):
        raise ValueError("Product fields belong to a product Goal.")
    if kind is None and not product_fields:
        try:
            read_baseline(project)
        except (FileNotFoundError, ValueError):
            pass
        else:
            raise ValueError("Specify goal_kind for an approved product. A product Goal requires its baseline and requirement IDs.")
    outcome = required_text(agreement, "outcome")
    scope = bullet_list(agreement, "scope")
    completion = bullet_list(agreement, "done_when")
    limits = required_text(agreement, "limits")
    product_context = ""
    if kind == "product" or product_fields:
        product = agreement.get("product")
        if not isinstance(product, dict):
            raise ValueError("product must describe the agreed output and this milestone's contribution.")
        product_objective = required_text(product, "objective")
        component = required_text(product, "component")
        output_effect = required_text(product, "output_effect")
        product_context = (
            f"Agreed final output\n{product_objective}\n\n"
            f"This milestone serves {component}. Observable outcome: {output_effect}\n\n"
        )
        digest = required_text(agreement, "acceptance_digest")
        if not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError("acceptance_digest must be the agreed SHA-256 baseline digest.")
        requirements = bullet_list(agreement, "requirement_ids")
        baseline, checkpoint_digest = read_baseline(project)
        if product_objective != baseline["objective"] or digest != checkpoint_digest:
            raise ValueError("The Goal must match the approved product and acceptance baseline.")
        ids = [identifier.strip() for identifier in agreement["requirement_ids"]]
        if (len(set(ids)) != len(ids) or any("\n" in identifier or "\r" in identifier for identifier in ids)
                or set(ids) - {row["id"] for row in baseline["requirements"]}):
            raise ValueError("Use distinct requirement IDs from the approved baseline.")
        boundary = agreement.get("boundary")
        decision = assess_work(project, baseline, digest, boundary)
        if boundary.get("kind") != "implementation" or set(boundary["requirements"]) != set(ids):
            raise ValueError("Check implementation admission for the exact milestone requirements.")
        if decision["state"] != "ready":
            raise ValueError(f"Product Goal cannot be prepared at this boundary: {decision['state']}.")
        product_context += f"Agreed baseline: {digest}\nThis milestone addresses:\n{requirements}\n\n"
    objective = f"""{outcome}

{product_context}Work in the approved project at {project}. Read SYNORA.md or the established project record for decisions, current mode, work state, and evidence.

Approved scope
{scope}

Finish when these conditions are verified
{completion}

Limits
{limits}

Follow the current mode and verified permissions. Proactively research, challenge and refine choices within delegation. Return implementation discoveries that affect domain meaning to the design peers. Seek user decisions only for reserved matters or changes outside delegation. Tie material changes to the governing decision and independent evidence of relevant domain, intent, technical and output checks. Use the project's approved execution and review routes.

After each result, verify it and update the project record. Check the applicable work, dependency and resource boundaries before dispatch, implementation or continuation. Reserve shared account capacity through the project coordinator. Use SYNORA's continuity check before ending a development turn. Act now on the next approved work or verify the bound native Goal's handoff. Honor project pauses and permission limits. At milestones or interruptions, explain the current phase, actual Goal state, next AI work and any user action in plain language."""
    if SECRET_MARKER.search(objective):
        raise ValueError("Remove token or private-key material before storing a Goal.")
    if len(objective) > 4000:
        raise ValueError("The rendered Goal exceeds Codex's 4,000-character limit. Shorten the agreement.")
    return {"project_directory": str(project), "mode": mode, "native_request": {"objective": objective}}


def main():
    from initialize_project import file_state
    from workspace_binding import BINDING_FILE, add_binding_arguments, binding_bytes, binding_for

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Approved project directory")
    parser.add_argument("--agreement", required=True, help="JSON file or - for standard input")
    add_binding_arguments(parser)
    arguments = parser.parse_args()
    try:
        project = arguments.project.resolve(strict=True)
        if not project.is_dir():
            raise ValueError("The project must be an existing directory.")
        binding, role = binding_for(project, arguments, expect_architect=True)
        if binding:
            if file_state(project / BINDING_FILE, binding_bytes(binding)) != "keep":
                raise ValueError("Initialize or reconcile the workspace binding before preparing a Goal.")
        if arguments.agreement == "-":
            agreement = json.load(sys.stdin)
        else:
            agreement = json.loads(Path(arguments.agreement).read_text(encoding="utf-8-sig"))
        plan = prepare_goal(project, agreement)
        if binding:
            plan["workspace_binding"] = binding
            plan["architect_session"] = role["session"]
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
