"""Assess product, work and pause boundaries from scoped project records."""

import argparse
import json
import math
import re
from pathlib import Path
from time import time

from check_acceptance import dependency_order, local_file, matches_file, read_baseline, text, valid_evidence


FRESH_SECONDS = 120
FEASIBILITY = {"exists", "accessible", "usable", "executed", "suitable"}
MOCK_FORMS = ("rendered", "interactive", "output", "text")
STATE = re.compile(r"^\x60{3}synora-lifecycle[ \t]*\r?\n(.*?)^\x60{3}[ \t]*$", re.M | re.S)


def object_field(record, key):
    value = record.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object.")
    return value


def identifiers(values, known, label):
    if (not isinstance(values, list) or any(not isinstance(value, str) for value in values)
            or len(set(values)) != len(values) or set(values) - set(known)):
        raise ValueError(f"{label} must contain distinct known IDs.")
    return set(values)


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def approved(record):
    return record.get("approved_by") == "researcher" and isinstance(record.get("approval"), str) and bool(record["approval"].strip())


def fresh(receipt, now):
    observed = receipt.get("observed_at")
    return number(observed) and 0 <= now - observed <= FRESH_SECONDS


def visible_requirements(baseline):
    visible = set()
    for row in baseline["requirements"]:
        value = row.get("researcher_visible", True)
        if type(value) is not bool:
            raise ValueError(f"Use false only for a requirement with no researcher-facing result: {row['id']}.")
        if value:
            visible.add(row["id"])
    return visible


def first_output_slice(baseline):
    mock = baseline["lifecycle"]["mock"]
    target = text(mock, "first_output_requirement")
    visible = visible_requirements(baseline)
    if target not in visible or target in baseline.get("deferrals", {}):
        raise ValueError("Choose one visible requirement as the first output target.")
    graph = {row["id"]: row.get("depends_on", []) for row in baseline["requirements"]}
    prerequisites = {target}
    for key in reversed(dependency_order(graph)):
        if key in prerequisites:
            prerequisites.update(graph[key])
    visible_prerequisites = prerequisites.intersection(visible) - {target}
    if visible_prerequisites:
        names = ", ".join(sorted(visible_prerequisites))
        raise ValueError(
            f"First output {target!r} depends on requirements treated as researcher-visible: {names}. "
            "Set researcher_visible: false on prerequisites that are purely internal. "
            "Keep prerequisites with their own researcher-facing result visible and choose a slice with one visible result."
        )
    return prerequisites


def validated_alignment(project, baseline, mock, covered):
    visible = visible_requirements(baseline)
    if not visible or visible - covered:
        raise ValueError("Show every researcher-visible requirement in the approved mock: "
                         + (", ".join(sorted(visible - covered)) or "mark what the researcher will see") + ".")
    if mock.get("form") not in MOCK_FORMS:
        raise ValueError("Record whether the reviewed mock was rendered, interactive, a concrete output or text.")
    if mock["form"] == "text":
        text(mock, "text_reason")
    alignment = object_field(mock, "alignment")
    if not matches_file(project, text(alignment, "path"), text(alignment, "sha256")):
        raise ValueError("Preserve the actual record of what the researcher reviewed during alignment.")
    first_output_slice(baseline)


def first_output_state(project, baseline, digest, current):
    """Check a bounded slice and its attributed review against the current approved baseline."""
    mock = baseline["lifecycle"]["mock"]
    if "alignment" not in mock:
        return "alignment_update_required", set()
    allowed = first_output_slice(baseline)
    record = current.get("first_output") if isinstance(current, dict) else None
    if (not isinstance(record, dict) or current.get("digest") != digest
            or record.get("baseline") != digest):
        return "first_output_slice_required", allowed
    if not valid_evidence(project, record, "release", "first_output", None):
        return "first_output_build", allowed
    artifacts = record["artifacts"]
    if mock["path"] in artifacts or mock["sha256"] in artifacts.values():
        return "first_output_build", allowed
    try:
        receipt = json.loads(local_file(project, record["receipt"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "first_output_build", allowed
    if (not isinstance(receipt, dict) or receipt.get("baseline") != digest
            or receipt.get("requirement") != mock["first_output_requirement"]
            or receipt.get("artifacts") != artifacts):
        return "first_output_build", allowed
    review = receipt.get("review")
    if (isinstance(review, dict) and approved(review) and review.get("outcome") == "aligned"):
        return "ready", allowed
    return "first_output_review_required", allowed


def validated_lifecycle(project, baseline):
    """Validate the approved baseline's static records, without refreshing any live evidence."""
    requirements = {row["id"] for row in baseline["requirements"]}
    lifecycle = object_field(baseline, "lifecycle")
    mock = object_field(lifecycle, "mock")
    if not approved(mock):
        raise ValueError("A researcher-approved mock is required before product development.")
    for field in ("intent", "workflow", "interpretation", "assumptions"):
        text(mock, field)
    covered = identifiers(mock.get("requirement_ids"), requirements, "Mock requirements")
    if not covered or not matches_file(project, text(mock, "path"), text(mock, "sha256")):
        raise ValueError("Preserve a matching approved mock and its covered requirements.")
    if "alignment" in mock:
        validated_alignment(project, baseline, mock, covered)
    dependencies = object_field(lifecycle, "dependencies")
    for identifier, row in dependencies.items():
        if not isinstance(row, dict) or row.get("importance") not in ("critical", "replaceable", "noncritical"):
            raise ValueError(f"Declare dependency importance for {identifier}.")
        for field in ("target", "environment", "impact"):
            text(row, field)
        if not identifiers(row.get("requirement_ids"), requirements, f"{identifier} requirements"):
            raise ValueError(f"Map {identifier} to at least one requirement.")
    resources = object_field(lifecycle, "resources")
    if not approved(resources) or type(resources.get("auto_resume")) is not bool:
        raise ValueError("Record researcher approval of the resource limits and resume policy.")
    if resources.get("control") not in ("assisted", "manual"):
        raise ValueError("Use assisted or manual control unless the runtime enforces stronger controls.")
    for field in ("pace", "reset_policy"):
        text(resources, field)
    accounts = object_field(resources, "accounts")
    if not accounts:
        raise ValueError("Resource agreement must name the accounts or local work allocation.")
    for account, agreement in accounts.items():
        if not isinstance(agreement, dict):
            raise ValueError(f"Record resource terms for {account}.")
        for field in ("provider", "plan", "reset"):
            text(agreement, field)
        funding = agreement.get("funding")
        if funding not in ("local", "subscription", "paid"):
            raise ValueError(f"Declare the approved funding route for {account}.")
        windows = object_field(agreement, "windows")
        if not windows:
            raise ValueError(f"Record a finite allocation for {account}.")
        for window, limit in windows.items():
            if not isinstance(limit, dict) or limit.get("metric") not in ("percent", "units", "spend"):
                raise ValueError(f"Declare the budget metric for {account}/{window}.")
            cap, reserve = limit.get("cap"), limit.get("reserve")
            if (not number(cap) or not number(reserve) or not 0 <= reserve < cap
                    or (limit["metric"] == "percent" and (cap > 100 or resources["control"] != "assisted"))):
                raise ValueError(f"Record a usable cap and reserve for {account}/{window}.")
        if funding == "paid":
            text(agreement, "currency")
            text(agreement, "purpose")
            if not approved(agreement) or not any(window["metric"] == "spend" for window in windows.values()):
                raise ValueError(f"Record a separate paid approval and spending cap for {account}.")
    return lifecycle


def dependency_holds(project, baseline, *, invalidated=()):
    holds = {}
    for identifier, row in baseline["lifecycle"]["dependencies"].items():
        if row["importance"] != "critical":
            continue
        probe = row.get("probe")
        checks = probe.get("checks") if isinstance(probe, dict) else None
        if (identifier not in invalidated and isinstance(probe, dict) and probe.get("outcome") == "passed"
                and probe.get("target") == row["target"] and probe.get("environment") == row["environment"]
                and isinstance(checks, dict) and all(checks.get(check) is True for check in FEASIBILITY)
                and valid_evidence(project, probe, "release", "execution", None)):
            continue
        for requirement in row["requirement_ids"]:
            holds.setdefault(requirement, []).append(identifier)
    graph = {row["id"]: row.get("depends_on", []) for row in baseline["requirements"]}
    for key in dependency_order(graph):
        inherited = {name for parent in graph[key] for name in holds.get(parent, [])}
        if inherited:
            holds[key] = sorted(set(holds.get(key, [])) | inherited)
    return holds


def budget_result(resources, boundary, now):
    """Use one coordinator's estimates, reservations and observations for the proposed batch."""
    accounts = resources["accounts"]
    estimates = object_field(boundary, "estimates")
    observations = object_field(boundary, "observations")
    reservations = object_field(boundary, "reservations")
    if not estimates or estimates.keys() - accounts.keys():
        return "resource_scope_unapproved"
    if boundary.get("operation", "run") != "run":
        return "funding_change_requires_approval"
    for account, demand in estimates.items():
        windows = accounts[account]["windows"]
        observed = observations.get(account, {})
        if not isinstance(demand, dict) or demand.keys() != windows.keys() or not isinstance(observed, dict):
            return "resource_window_missing"
        for window, limit in windows.items():
            cost = demand[window]
            snapshot = observed.get(window, {})
            if not number(cost) or cost < 0 or (cost == 0 and accounts[account]["funding"] != "local"):
                return "resource_estimate_missing"
            if not isinstance(snapshot, dict) or not fresh(snapshot, now):
                return "resource_observation_missing"
            used = snapshot.get("used")
            cycle = snapshot.get("cycle")
            if not number(used) or used < 0 or not isinstance(cycle, str) or not cycle.strip():
                return "resource_observation_missing"
            if limit["metric"] == "percent":
                reset = snapshot.get("resets_at")
                if snapshot.get("source") != "provider" or used > 100 or not number(reset) or reset <= now:
                    return "provider_window_unverified"
            elif snapshot.get("source") != ("ledger" if limit["metric"] == "units" else "billing"):
                return "resource_observation_missing"
            pending = 0
            for reservation in reservations.values():
                if not isinstance(reservation, dict) or reservation.get("account") not in accounts:
                    return "reservation_unverified"
                if reservation["account"] != account:
                    continue
                windows_reserved = reservation.get("windows")
                entry = windows_reserved.get(window) if isinstance(windows_reserved, dict) else None
                if (not isinstance(entry, dict) or entry.get("cycle") != cycle
                        or not number(entry.get("amount")) or entry["amount"] < 0):
                    return "reservation_unverified"
                pending += entry["amount"]
            if used + pending + cost > limit["cap"] - limit["reserve"]:
                return "resource_limit"
    return "ready"


def pause_result(pause, resources, boundary, now):
    """An observed pause is a prerequisite for resuming. This function never wakes a role."""
    reason = pause.get("reason")
    if reason not in ("user", "budget"):
        raise ValueError("Pause reason must be user or budget.")
    pause_id = text(pause, "id")
    inventory = object_field(pause, "runtime")
    expected = pause.get("expected")
    actors = object_field(inventory, "actors")
    if (not isinstance(expected, list) or not expected or any(not isinstance(item, str) for item in expected)
            or len(set(expected)) != len(expected)):
        raise ValueError("Record the registered role, worker and continuation IDs.")
    if (set(expected) != actors.keys() or not fresh(inventory, now)
            or inventory.get("complete") is not True or inventory.get("dispatch_fenced") is not True
            or any(state not in ("paused", "stopped", "drained") for state in actors.values())
            or not pause.get("checkpoint")):
        return "pause_pending"
    resume = pause.get("resume")
    if not isinstance(resume, dict) or resume.get("pause_id") != pause_id:
        return "paused"
    if resume.get("mode") == "manual":
        if resume.get("requested_by") != "researcher" or not resume.get("request"):
            return "paused"
    elif resume.get("mode") == "automatic":
        if reason == "user" or not resources.get("auto_resume"):
            return "paused"
        old_windows = object_field(pause, "limit_windows")
        observations = object_field(boundary, "observations")
        if not old_windows:
            return "await_verified_reset"
        for account, windows in old_windows.items():
            agreed = resources["accounts"].get(account, {}).get("windows", {})
            if not isinstance(windows, dict) or not windows:
                return "await_verified_reset"
            for window, previous in windows.items():
                account_observation = observations.get(account)
                snapshot = account_observation.get(window) if isinstance(account_observation, dict) else None
                if (agreed.get(window, {}).get("metric") != "percent" or not isinstance(snapshot, dict)
                        or snapshot.get("source") != "provider" or not fresh(snapshot, now)
                        or not isinstance(previous, dict) or not previous.get("cycle")
                        or not snapshot.get("cycle") or snapshot["cycle"] == previous["cycle"]
                        or not number(previous.get("resets_at"))
                        or not previous["resets_at"] <= snapshot["observed_at"]
                        or not number(snapshot.get("resets_at")) or snapshot["resets_at"] <= now):
                    return "await_verified_reset"
    else:
        return "paused"
    if pause.get("workspace") != boundary.get("workspace") or pause.get("baseline") != boundary.get("digest"):
        return "reconcile_resume_state"
    for field in ("workspace", "baseline", "checkpoint", "goal", "cohort", "tasks"):
        if not pause.get(field) or resume.get(field) != pause[field]:
            return "reconcile_resume_state"
    prior_windows = pause.get("limit_windows", {})
    estimates = object_field(boundary, "estimates")
    if reason == "budget" and (not isinstance(prior_windows, dict) or not prior_windows
                                or prior_windows.keys() - estimates.keys()):
        return "reconcile_resume_state"
    return "resume_ready"


def scoped_boundary(project, digest, request):
    if not isinstance(request, dict) or request.get("digest") != digest or request.get("workspace") != str(project):
        raise ValueError("Read the work boundary for this workspace and approved baseline digest.")


def read_work_state(project):
    try:
        checkpoint = local_file(project, "SYNORA.md").read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    blocks = STATE.findall(checkpoint)
    if not blocks:
        return None
    if len(blocks) != 1:
        raise ValueError("Keep one synora-lifecycle checkpoint block for governed project work.")
    current = json.loads(blocks[0])
    if not isinstance(current, dict):
        raise ValueError("Record lifecycle state as an object in the checkpoint.")
    return current


def checkpoint_boundary(project, digest, request, *, current=None):
    """Load durable holds from the same checkpoint, preserving fresh request observations."""
    scoped_boundary(project, digest, request)
    current = read_work_state(project) if current is None else current
    if current is None:
        raise ValueError("Keep one synora-lifecycle checkpoint block for governed project work.")
    if current.get("digest") != digest:
        raise ValueError("Reconcile existing holds and reservations with the approved baseline.")
    canonical = {key: current[key] for key in
                 ("reservations", "invalidated_dependencies", "intent_change", "pause", "first_output")
                 if key in current}
    for key in ("reservations", "invalidated_dependencies", "intent_change", "pause", "first_output"):
        if key in request and key != "pause" and request[key] != canonical.get(key):
            raise ValueError(f"Reconcile {key} against the project checkpoint before working.")
    if "reservations" not in canonical:
        raise ValueError("Check the project coordinator's outstanding reservations.")
    if "pause" in canonical:
        pause = canonical["pause"]
        if not isinstance(pause, dict):
            raise ValueError("Store the active pause in the project checkpoint.")
        fresh_pause = request.get("pause", {})
        if not isinstance(fresh_pause, dict) or any(
            value != pause.get(key) for key, value in fresh_pause.items() if key != "runtime"
        ):
            raise ValueError("Reconcile the existing pause before acting on a request.")
        canonical["pause"] = {**pause, "runtime": fresh_pause.get("runtime", {"actors": {}})}
    elif "pause" in request:
        raise ValueError("Record the pause in the checkpoint before administering resume.")
    return {**request, **canonical}


def pending_intent_requirements(request, digest, baseline):
    change = request.get("intent_change")
    if change is None:
        return set()
    if not isinstance(change, dict) or change.get("baseline") != digest:
        raise ValueError("Bind the pending intent change to the current baseline.")
    text(change, "difference")
    graph = {row["id"]: row.get("depends_on", []) for row in baseline["requirements"]}
    affected = identifiers(change.get("requirements"), graph, "Changed requirements")
    if not affected:
        raise ValueError("Identify requirements affected by the pending intent change.")
    for key in dependency_order(graph):
        if affected.intersection(graph[key]):
            affected.add(key)
    return affected


def work_holds(project, baseline, digest, request):
    scoped_boundary(project, digest, request)
    lifecycle = baseline["lifecycle"]
    invalidated = identifiers(request.get("invalidated_dependencies", []), lifecycle["dependencies"], "Invalidated dependencies")
    affected = pending_intent_requirements(request, digest, baseline)
    holds = dependency_holds(project, baseline, invalidated=invalidated)
    result = {key: {"status": "blocked", "owner": "Architect",
                    "reason": "Establish feasibility for " + ", ".join(dependencies) + ".",
                    "resume": "Verify the critical dependencies or agree to a feasible substitute."}
              for key, dependencies in holds.items()}
    for key in affected:
        result[key] = {"status": "blocked", "owner": "Architect",
                       "reason": "The implementation would depart from approved product intent.",
                       "resume": "Agree on the visible change and bind the revised approval."}
    stage, slice_ids = first_output_state(project, baseline, digest, request)
    if stage == "first_output_build":
        for row in baseline["requirements"]:
            key = row["id"]
            if key not in slice_ids and key not in result:
                result[key] = {"status": "blocked", "owner": "Architect",
                               "reason": "Produce the bounded first output before expanding implementation.",
                               "resume": "Show that output beside the approved mock and record the researcher’s review."}
    return result


def assess_work(project, baseline, digest, request, *, now=None):
    lifecycle = validated_lifecycle(project, baseline)
    request = checkpoint_boundary(project, digest, request)
    now = time() if now is None else now
    resources = lifecycle["resources"]
    pause = request.get("pause")
    if "pause" in request and not isinstance(pause, dict):
        raise ValueError("Record the project pause as an object.")
    pause_state = pause_result(pause, resources, request, now) if isinstance(pause, dict) else None
    if pause_state is not None and pause_state != "resume_ready":
        return {"state": pause_state}
    if pause_state == "resume_ready":
        checkpoint = pause["checkpoint"]
        if (not isinstance(checkpoint, dict) or not isinstance(checkpoint.get("path"), str)
                or not matches_file(project, checkpoint["path"], checkpoint.get("sha256"))):
            return {"state": "reconcile_resume_state"}

    known = {row["id"] for row in baseline["requirements"]}
    work = identifiers(request.get("requirements"), known, "Work requirements")
    kind = request.get("kind")
    if kind not in ("implementation", "validation", "reversible"):
        raise ValueError("Specify implementation, validation or reversible work.")
    if not work:
        raise ValueError("Map the proposed work to its affected requirements.")
    invalidated = identifiers(request.get("invalidated_dependencies", []), lifecycle["dependencies"], "Invalidated dependencies")
    affected = pending_intent_requirements(request, digest, baseline)
    if work & affected and kind == "implementation":
        return {"state": "intent_approval_required", "requirements": sorted(work & affected)}
    holds = dependency_holds(project, baseline, invalidated=invalidated)
    blocked = {key: holds[key] for key in sorted(work & holds.keys())}
    if blocked and kind == "implementation":
        return {"state": "dependency_unverified", "dependencies": blocked}
    if kind == "implementation":
        stage, slice_ids = first_output_state(project, baseline, digest, request)
        if stage == "first_output_build" and not work <= slice_ids:
            return {"state": "first_output_review_required", "first_output_requirements": sorted(slice_ids)}
        if stage not in ("ready", "first_output_build"):
            return {"state": stage, "first_output_requirements": sorted(slice_ids)}
    if kind == "reversible":
        text(request, "reuse_if_dependency_fails")
    resources_state = budget_result(resources, request, now)
    return {"state": (pause_state or "ready") if resources_state == "ready" else resources_state}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("boundary", type=Path)
    args = parser.parse_args()
    try:
        project = args.project.resolve(strict=True)
        baseline, digest = read_baseline(project)
        request = json.loads(args.boundary.read_text(encoding="utf-8"))
        result = assess_work(project, baseline, digest, request)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, indent=2))
    return 0 if result["state"] == "ready" else 2


if __name__ == "__main__":
    raise SystemExit(main())
