"""Summarize project-scoped readiness evidence without contacting the runtime."""

import argparse
import json
import math
import sys
from pathlib import Path


ROLES = {"architect": "codex", "coarchitect": "claude"}
CONVERSATIONAL_SURFACES = {"structured_chat", "terminal_backed_chat"}
STATUS_OVERRIDES = {"degraded", "recovering", "consent_required", "blocked"}
PROFILES = ("new_orca_project", "existing_project", "other_runtime")
GOAL_STATES = ("active", "paused", "blocked", "usageLimited", "budgetLimited", "complete")


def section(source, name):
    value = source.get(name)
    return value if isinstance(value, dict) else {}


def present(record, *fields):
    return all(isinstance(record.get(key), str) and record[key].strip() for key in fields)


def observed_chat(record):
    return record.get("client_view") == "chat" and present(record, "view_evidence")


def confirmed_roles(roles, workspace, checkpoint):
    return {
        name: role
        for name, agent in ROLES.items()
        if (role := section(roles, name)).get("agent") == agent
        and role.get("workspace") == workspace
        and role.get("checkpoint") == checkpoint
        and checkpoint
        and role.get("registered") is True
        and present(role, "session", "provider", "model", "evidence")
    }


def review_kind(review):
    if review.get("state") != "completed" or not present(review, "artifact", "evidence"):
        return "pending"
    implementer = section(review, "implementer")
    reviewer = section(review, "reviewer")
    if not all(present(actor, "session", "provider", "model") for actor in (implementer, reviewer)):
        return "attribution_pending"
    if implementer["session"] == reviewer["session"]:
        return "self_review"
    if review.get("independent") is not True:
        return "independence_pending"
    if implementer["model"].casefold() == reviewer["model"].casefold():
        return "same_model_review"
    if implementer["provider"].casefold() == reviewer["provider"].casefold():
        return "cross_model_review"
    return "cross_provider_review"


def actor_matches(actor, role):
    return all(actor.get(key) == role.get(key) for key in ("session", "provider", "model"))


def correlated_orca_reply(transcript, task):
    """Select the attributed review after its exact Task request and before any newer request."""
    if (not present(task, "id", "dispatch", "result")
            or transcript.get("dispatchId") != task["dispatch"]
            or transcript.get("provider") != "claude" or transcript.get("source") != "transcript"
            or transcript.get("sourceExact") is not True):
        return False
    projection = section(transcript, "projection")
    if projection and any(projection.get(name) != task.get(key) for name, key in (
        ("runId", "run"), ("taskId", "id"), ("dispatchId", "dispatch"),
    )):
        return False
    messages = section(transcript, "transcript").get("messages")
    if not isinstance(messages, list) or not all(isinstance(message, dict) for message in messages):
        return False
    marker = f"Your task ID is: {task['id']}"

    def text_parts(message):
        blocks = message.get("blocks")
        return [block["text"] for block in blocks if isinstance(block, dict)
                and block.get("type") == "text" and isinstance(block.get("text"), str)] if isinstance(blocks, list) else []

    requests = [i for i, message in enumerate(messages) if message.get("role") == "user"
                and any(marker in text.splitlines() for text in text_parts(message))]
    if len(requests) != 1:
        return False
    for message in messages[requests[0] + 1:]:
        if message.get("role") == "user":
            break
        if (message.get("id") == task["result"] and message.get("role") == "assistant"
                and any(text.strip() for text in text_parts(message))):
            return True
    return False


def confirmed_orca_completion(inventory, task):
    if not present(task, "run", "id") or inventory.get("runId") != task["run"]:
        return False
    tasks = inventory.get("tasks")
    if not isinstance(tasks, list):
        return False
    matches = [row for row in tasks if isinstance(row, dict) and row.get("id") == task["id"]]
    return len(matches) == 1 and matches[0].get("status") == "completed"


def collaboration_result(roles, exchange, review, task):
    architect = roles.get("architect", {})
    partner = roles.get("coarchitect", {})
    distinct = bool(architect and partner and architect["session"] != partner["session"])
    persistent = distinct and all(role.get("persistent") is True for role in roles.values())
    conversational = persistent and all(
        isinstance(role.get("surface"), str) and role["surface"] in CONVERSATIONAL_SURFACES
        and observed_chat(role)
        for role in roles.values()
    )
    round_trip = (
        distinct
        and exchange.get("from") == architect["session"]
        and exchange.get("to") == partner["session"]
        and exchange.get("reply_from") == partner["session"]
        and exchange.get("reply_to") == exchange.get("request")
        and present(exchange, "request", "response", "evidence")
        and exchange["response"] != exchange["request"]
    )
    kind = review_kind(review)
    coverage = review.get("coverage", [])
    coverage = sorted({
        value for value in coverage if isinstance(value, str) and value in
        ("domain", "intent", "implementation", "interpretation")
    }) if isinstance(coverage, list) else []
    required_review = (
        distinct and kind == "cross_provider_review" and bool(coverage)
        and actor_matches(section(review, "implementer"), architect)
        and actor_matches(section(review, "reviewer"), partner)
    )
    completed_task = (
        round_trip and required_review and task.get("state") == "completed"
        and task.get("reviewer") == partner["session"]
        and task.get("artifact") == review.get("artifact")
        and task.get("request") == exchange.get("request")
        and task.get("result") == exchange.get("response")
        and task.get("completion") in ("worker_done", "verified_artifact")
        and (task.get("completion") == "worker_done"
             or task.get("dispatch_state") in ("settled", "fenced"))
        and present(task, "run", "id", "dispatch", "artifact", "evidence")
    )
    return {
        "registered_roles": distinct,
        "persistent_roles": persistent,
        "conversational_roles": conversational,
        "sidebar_confirmed": distinct and all(
            role.get("sidebar") == "observed" and present(role, "sidebar_evidence")
            for role in roles.values()
        ),
        "round_trip": round_trip,
        "review_kind": kind,
        "review_coverage": coverage,
        "required_review": required_review,
        "task_completed": completed_task,
    }


def check_state(verified, note):
    state = note.get("state")
    if isinstance(state, str) and state in STATUS_OVERRIDES and present(note, "evidence", "next"):
        return {"state": state, "evidence": note["evidence"], "next": note["next"]}
    return {"state": "ready" if verified else "pending"}


def goal_result(goal, architect, task, task_completed, codex_goal):
    state = goal.get("state")
    state = "complete" if state == "completed" else state
    state = state if state in GOAL_STATES else "unknown"
    bound = bool(architect) and task_completed and (
        goal.get("session") == architect["session"] and goal.get("after_task") == task.get("id")
        and goal.get("run") == task.get("run") and goal.get("after_dispatch") == task.get("dispatch")
    )
    result = {"lifecycle_state": state}
    if codex_goal is not None:
        receipt = section(codex_goal, "goal") if isinstance(codex_goal, dict) else {}
        if isinstance(codex_goal, dict) and "thread_id" in codex_goal:
            result["receipt_correlated"] = (
                state != "unknown" and present(goal, "thread", "id")
                and codex_goal.get("thread_id") == goal["thread"]
                and codex_goal.get("goal_id") == goal["id"] and codex_goal.get("status") == state
                and type(goal.get("created_at_ms")) is int
                and codex_goal.get("created_at_ms") == goal["created_at_ms"]
            )
        else:
            result["receipt_correlated"] = (
                state != "unknown" and present(goal, "thread") and receipt.get("threadId") == goal["thread"]
                and type(goal.get("created_at")) is int and receipt.get("createdAt") == goal["created_at"]
                and receipt.get("status") == state
            )
        bound = bound and result["receipt_correlated"]
    result["continuation_observed"] = bound and present(goal, "continuation")
    result["capability_verified"] = (
        result["continuation_observed"] and state != "unknown" and present(goal, "id", "activation")
    )
    return result


def confirmed_post_task_turn(turn, goal, task):
    if not isinstance(turn, dict) or not present(goal, "thread") or not present(turn, "turn"):
        return False
    start, complete, answer = (turn.get(key) for key in (
        "native_turn_started", "completion_unix", "answer_written"
    ))
    return (
        all(type(value) is int or (type(value) is float and math.isfinite(value))
            for value in (start, complete, answer))
        and complete < start <= answer
        and turn.get("thread") == goal["thread"] and turn.get("native_goal_id") == goal.get("id")
        and all(turn.get(key) == task.get(source_key) for key, source_key in (
            ("run", "run"), ("task", "id"), ("dispatch", "dispatch"), ("review_reply", "result")
        ))
        and turn.get("scheduler_context_observed") is True
        and type(turn.get("new_user_messages")) is int and turn["new_user_messages"] == 0
    )


def assess(source, orca_transcript=None, codex_goal=None, *, orca_tasks=None,
           codex_continuation=None, release_check=False):
    if not isinstance(source, dict) or not present(source, "workspace"):
        raise ValueError("Supply the exact runtime workspace identity in an evidence object.")
    mode = source.get("mode", 2)
    if type(mode) is not int or mode not in (1, 2, 3):
        raise ValueError("mode must be 1, 2, or 3.")
    profile = source.get("profile", "new_orca_project")
    if profile not in PROFILES:
        raise ValueError("profile must be new_orca_project, existing_project, or other_runtime.")
    bootstrap = section(source, "bootstrap")
    communication = section(source, "communication")
    checkpoint = bootstrap.get("checkpoint") if present(bootstrap, "checkpoint") else None
    roles = confirmed_roles(section(source, "roles"), source["workspace"], checkpoint)
    task = section(source, "task")
    collaboration = collaboration_result(
        roles, section(source, "exchange"), section(source, "review"), task
    )
    if orca_transcript is not None:
        correlation = isinstance(orca_transcript, dict) and correlated_orca_reply(orca_transcript, task)
        collaboration["transcript_correlated"] = correlation
        collaboration["task_completed"] = collaboration["task_completed"] and correlation
    if orca_tasks is not None:
        confirmed = isinstance(orca_tasks, dict) and confirmed_orca_completion(orca_tasks, task)
        collaboration["task_completion_confirmed"] = confirmed
        collaboration["task_completed"] = collaboration["task_completed"] and confirmed
    sidebar_required = profile == "new_orca_project"
    collaboration["sidebar_required"] = sidebar_required
    goal_evidence = section(source, "goal")
    goal = goal_result(goal_evidence, roles.get("architect", {}), task,
                       collaboration["task_completed"], codex_goal)
    if codex_continuation is not None:
        goal["post_task_turn_correlated"] = confirmed_post_task_turn(codex_continuation, goal_evidence, task)
        goal["continuation_observed"] = goal["continuation_observed"] and goal["post_task_turn_correlated"]
        goal["capability_verified"] = goal["capability_verified"] and goal["post_task_turn_correlated"]
    permission = section(source, "permissions")
    verified = {
        "bootstrap": bootstrap.get("entry") == "conversation"
        and present(bootstrap, "checkpoint", "handoff", "workspace_evidence"),
        "communication": observed_chat(communication)
        and communication.get("visual") in ("rendered", "fallback")
        and present(communication, "answer", "decision", "visual_evidence"),
        "collaboration": all(collaboration[key] for key in (
            "conversational_roles", "round_trip", "required_review", "task_completed"
        )) and (collaboration["sidebar_confirmed"] or not sidebar_required),
        "goal": goal["capability_verified"] and goal["lifecycle_state"] == "active",
        "permissions": len(roles) == len(ROLES) and all(
            proof.get("session") == role["session"]
            and proof.get("external") in ("verified", "not_required")
            and present(proof, "startup", "allowed", "refused")
            for name, role in roles.items()
            for proof in (section(permission, name),)
        ),
    }
    issues = section(source, "issues")
    checks = {name: check_state(value, section(issues, name)) for name, value in verified.items()}
    verified_integration = goal["capability_verified"] and all(
        check["state"] == "ready" for name, check in checks.items() if name != "goal"
    )
    report = {
        "mode": mode,
        "profile": profile,
        "readiness": "ready" if all(check["state"] == "ready" for check in checks.values()) else "incomplete",
        "integration_verification": "verified" if verified_integration else "incomplete",
        "checks": checks,
        "collaboration": collaboration,
        "goal": goal,
        "visual": communication.get("visual") if verified["communication"] else "unverified",
    }
    if release_check:
        runtime_checks = {
            "orca_transcript": collaboration.get("transcript_correlated", False),
            "orca_task_inventory": collaboration.get("task_completion_confirmed", False),
            "codex_goal": goal.get("receipt_correlated", False),
            "codex_post_task_turn": goal.get("post_task_turn_correlated", False),
        }
        report["runtime_verification"] = {
            "state": "verified" if verified_integration and all(runtime_checks.values()) else "incomplete",
            "checks": runtime_checks,
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", help="JSON evidence file or - for standard input")
    parser.add_argument("--orca-transcript", type=Path, help="Scoped Orca worker-read transcript JSON")
    parser.add_argument("--orca-tasks", type=Path, help="Scoped Orca task-list JSON for the current Run")
    parser.add_argument("--codex-goal", type=Path, help="Scoped Codex Goal JSON-RPC response or native store record")
    parser.add_argument("--codex-continuation", type=Path, help="Scoped evidence from the persisted Codex Goal turn")
    parser.add_argument("--release-check", action="store_true", help="Require all runtime receipts and client checks")
    args = parser.parse_args()
    try:
        source = json.load(sys.stdin) if args.evidence == "-" else json.loads(
            Path(args.evidence).read_text(encoding="utf-8-sig")
        )

        def record_from(path, *, envelope=False):
            if path is None:
                return None
            response = json.loads(path.read_text(encoding="utf-8-sig"))
            if not isinstance(response, dict):
                return {}
            return section(response, "result") if envelope or "result" in response else response

        result = assess(source, record_from(args.orca_transcript, envelope=True), record_from(args.codex_goal),
                        orca_tasks=record_from(args.orca_tasks, envelope=True),
                        codex_continuation=record_from(args.codex_continuation), release_check=args.release_check)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, indent=2))
    if args.release_check and result["runtime_verification"]["state"] != "verified":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
