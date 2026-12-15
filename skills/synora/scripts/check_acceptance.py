"""Evaluate an agreed, evidence-backed release baseline without mutating it."""

import argparse
import hashlib
import json
import re
from pathlib import Path


BLOCK = re.compile(r"^\x60{3}synora-acceptance[ \t]*\r?\n(.*?)^\x60{3}[ \t]*$", re.M | re.S)
STATES = ("not_started", "design_in_progress", "designed", "implemented", "partially_verified",
          "verified", "blocked", "explicitly_deferred")
SCOPES = ("prototype", "synthetic", "release")
CHECKS = ("function", "data", "scientific", "technical", "independent", "access", "delivery")


def text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Acceptance field {key} must contain text.")
    return value


def local_file(project, relative):
    """Resolve only a regular, unlinked file under the confirmed project root."""
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Acceptance records must use paths inside the project.")
    target = project / path
    if target.resolve(strict=True) != target or not target.is_file():
        raise ValueError("Acceptance records must use regular files without symlinks.")
    return target


def dependency_order(graph):
    ordered = []
    remaining = dict(graph)
    while remaining:
        ready = [key for key, deps in remaining.items() if all(dep in ordered for dep in deps)]
        if not ready:
            raise ValueError("Acceptance dependencies contain a cycle.")
        for key in ready:
            ordered.append(key)
            del remaining[key]
    return ordered


def read_baseline(project):
    checkpoint = local_file(project, "SYNORA.md").read_text(encoding="utf-8")
    matches = BLOCK.findall(checkpoint)
    if len(matches) != 1:
        raise ValueError("Put one agreed synora-acceptance JSON block in the project checkpoint.")
    baseline = json.loads(matches[0])
    if not isinstance(baseline, dict) or baseline.get("approved_by") != "researcher":
        raise ValueError("Baseline needs researcher attribution.")
    for key in ("objective", "release", "approval"):
        text(baseline, key)
    if baseline.get("scope") not in ("initial_release", "final_product"):
        raise ValueError("Baseline scope must be initial_release or final_product.")
    rows = baseline.get("requirements")
    if not isinstance(rows, list) or not rows:
        raise ValueError("The agreed acceptance baseline must list its required criteria.")
    requirements = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each acceptance requirement must be an object.")
        identifier = text(row, "id")
        if identifier != identifier.strip() or "\n" in identifier or "\r" in identifier:
            raise ValueError("Acceptance IDs must fit on one line without surrounding spaces.")
        if identifier in requirements:
            raise ValueError(f"Duplicate requirement {identifier}.")
        for key in ("criterion", "reason", "intent", "component"):
            text(row, key)
        required = row.get("requires")
        if not isinstance(required, dict) or not required or any(
            check not in CHECKS or scope not in SCOPES for check, scope in required.items()
        ):
            raise ValueError(f"{identifier} needs named evidence checks and scopes.")
        dependencies = row.get("depends_on", [])
        if not isinstance(dependencies, list) or any(not isinstance(item, str) for item in dependencies):
            raise ValueError(f"{identifier} dependencies must be requirement IDs.")
        requirements[identifier] = row
    graph = {key: row.get("depends_on", []) for key, row in requirements.items()}
    if any(set(dependencies) - requirements.keys() for dependencies in graph.values()):
        raise ValueError("An acceptance dependency is missing from the baseline.")
    dependency_order(graph)
    deferrals = baseline.get("deferrals", {})
    if not isinstance(deferrals, dict) or deferrals.keys() - requirements.keys():
        raise ValueError("Deferrals must refer to requirements in the baseline.")
    for decision in deferrals.values():
        if not isinstance(decision, dict) or decision.get("approved_by") != "researcher":
            raise ValueError("A release deferral needs researcher attribution.")
        for key in ("decision", "reason", "target_release"):
            text(decision, key)
        if decision["target_release"] == baseline["release"]:
            raise ValueError("A deferral must name a different release.")
    canonical = json.dumps(baseline, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return baseline, hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def matches_file(project, name, expected):
    try:
        path = local_file(project, name)
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(65536), b""):
                digest.update(chunk)
        return digest.hexdigest() == expected
    except (OSError, ValueError):
        return False


def valid_evidence(project, record, required_scope, check, implementer):
    if not isinstance(record, dict) or record.get("scope") != required_scope:
        return False
    if check == "independent":
        reviewer = record.get("reviewer")
        if (not isinstance(implementer, str) or not implementer.strip()
                or not isinstance(reviewer, str) or not reviewer.strip() or reviewer == implementer):
            return False
    artifacts = record.get("artifacts")
    path = record.get("receipt")
    return (isinstance(path, str) and matches_file(project, path, record.get("sha256"))
            and isinstance(artifacts, dict) and bool(artifacts) and path not in artifacts
            and all(matches_file(project, name, digest) for name, digest in artifacts.items()))


def evaluate(project, product, acceptance):
    from check_lifecycle import dependency_holds, first_output_state, read_work_state, validated_lifecycle

    if not isinstance(acceptance, dict):
        raise ValueError("Provide acceptance progress and a separately recorded approved digest.")
    baseline, digest = read_baseline(project)
    if digest != acceptance.get("approved_digest") or baseline["objective"] != product["objective"]:
        raise ValueError("The current baseline differs from the agreed digest or product objective.")
    progress = acceptance.get("progress")
    if not isinstance(progress, dict):
        raise ValueError("Acceptance progress must be keyed by the baseline requirement IDs.")
    required_ids = {row["id"] for row in baseline["requirements"]}
    if progress.keys() - required_ids:
        raise ValueError("Progress includes a requirement outside the approved baseline.")
    lifecycle = validated_lifecycle(project, baseline) if "lifecycle" in baseline else None
    mock = lifecycle["mock"] if lifecycle else {}
    external_holds = dependency_holds(project, baseline) if lifecycle else {}

    verified = []
    deferred = []
    pending = []
    for requirement in baseline["requirements"]:
        key = requirement["id"]
        item = progress.get(key, {})
        if not isinstance(item, dict) or item.get("status", "not_started") not in STATES:
            raise ValueError(f"Invalid progress state for {key}.")
        status = item.get("status", "not_started")
        artifacts = item.get("evidence", {})
        if not isinstance(artifacts, dict):
            raise ValueError(f"{key} evidence must be keyed by the required checks.")
        missing = [check for check, scope in requirement["requires"].items()
                   if not valid_evidence(project, artifacts.get(check), scope, check, item.get("implementer"))]
        if key in mock.get("requirement_ids", []):
            alignment = artifacts.get("mock_alignment")
            if (not valid_evidence(project, alignment, "release", "mock_alignment", None)
                    or alignment.get("baseline") != digest or alignment.get("mock_sha256") != mock["sha256"]
                    or alignment.get("outcome") != "aligned"
                    or mock["path"] in alignment["artifacts"]
                    or ("alignment" in mock and (alignment.get("reviewed_by") != "researcher"
                        or not isinstance(alignment.get("review"), str) or not alignment["review"].strip()))):
                missing.append("mock_alignment")
        if status == "explicitly_deferred" and key in baseline.get("deferrals", {}):
            deferred.append(key)
        elif status == "verified" and not missing and key not in external_holds:
            verified.append(key)
        else:
            pending.append({"id": key, "component": requirement["component"], "status": status,
                            "missing_checks": missing, "depends_on": requirement.get("depends_on", [])})
            if key in external_holds:
                pending[-1]["external_holds"] = external_holds[key]
    # A downstream result cannot pass when a prerequisite remains unverified.
    required = {row["id"]: row for row in baseline["requirements"]}
    order = dependency_order({key: row.get("depends_on", []) for key, row in required.items()})
    for key in order:
        if key in verified and any(dep not in verified for dep in required[key].get("depends_on", [])):
            verified.remove(key)
            row = required[key]
            pending.append({"id": key, "component": row["component"], "status": "dependency_pending",
                            "missing_checks": [], "depends_on": row["depends_on"]})
    stage = first_output_state(project, baseline, digest, read_work_state(project))[0] if lifecycle else "legacy"
    return {"release": baseline["release"], "scope": baseline["scope"], "digest": digest,
            "verified": verified, "deferred": deferred, "pending": pending, "first_output": stage,
            "ready": not pending and stage in ("ready", "legacy")}


def eligible_work(gate, progress, *, requirement_ids=None, implementation_holds=None):
    confirmed = set(gate["verified"])
    holds = []
    needs_triage = False
    for requirement in gate["pending"]:
        if requirement_ids is not None and requirement["id"] not in requirement_ids:
            continue
        if set(requirement["depends_on"]) - confirmed:
            continue
        key = requirement["id"]
        work = progress.get(key, {}).get("next")
        hold = (implementation_holds or {}).get(key)
        if not isinstance(work, dict) or work.get("status") not in ("ready", "user", "blocked"):
            needs_triage = True
        elif work["status"] == "ready" and hold:
            holds.append((key, hold))
        elif work["status"] == "ready" and requirement.get("external_holds"):
            holds.append((key, {"status": "blocked", "owner": "Architect",
                               "reason": "Verify critical dependencies before dependent implementation.",
                               "resume": "Confirm the exact resource or seek approval for a materially different substitute."}))
        elif work["status"] == "ready" and requirement["status"] != "blocked":
            text(work, "action")
            return key, work
        elif work["status"] in ("user", "blocked"):
            holds.append((key, work))
        else:
            needs_triage = True
    return holds[0] if holds and not needs_triage else (None, None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Read the baseline and report its digest")
    args = parser.parse_args()
    try:
        baseline, digest = read_baseline(args.project.resolve(strict=True))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps({"release": baseline["release"], "digest": digest}))


if __name__ == "__main__":
    main()
