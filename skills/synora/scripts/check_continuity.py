"""Decide the Architect's next action using the checkpoint and a scoped runtime observation."""

import argparse
import json
import math
import sys
from pathlib import Path
from time import time

from check_acceptance import eligible_work, evaluate
from initialize_project import file_state
from workspace_binding import BINDING_FILE, add_binding_arguments, binding_bytes, binding_for


GOAL_STATES = ("active", "paused", "blocked", "usageLimited", "budgetLimited", "complete")
MAX_RECEIPT_AGE = 120


def required_text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text.")
    return value


def scoped_goal(observation, thread):
    if observation is None:
        return "unverified", None
    if not isinstance(observation, dict) or observation.get("thread") != thread:
        raise ValueError("Read the native Goal on the current Architect thread.")
    observed_at = observation.get("observed_at")
    if (type(observed_at) not in (int, float) or not math.isfinite(observed_at)
            or not 0 <= time() - observed_at <= MAX_RECEIPT_AGE):
        raise ValueError("Read the current native Goal again before deciding this boundary.")
    response = observation.get("response")
    if not isinstance(response, dict) or not isinstance(response.get("result"), dict):
        raise ValueError("Supply the successful native Goal response.")
    result = response["result"]
    if "error" in response or "goal" not in result:
        raise ValueError("A failed Goal lookup cannot establish an absent Goal.")
    goal = result["goal"]
    if goal is None:
        return "absent", None
    if (not isinstance(goal, dict) or goal.get("threadId") != thread
            or goal.get("status") not in GOAL_STATES
            or type(goal.get("createdAt")) is not int):
        raise ValueError("The native Goal receipt is invalid or belongs to another thread.")
    required_text(goal, "objective")
    return goal["status"], goal


def verified_followup(turn, thread, goal):
    """A scoped, runtime-observed turn summary, independent of the Goal receipt."""
    return bool(
        goal and isinstance(turn, dict) and turn.get("thread") == thread
        and turn.get("goal_objective") == goal["objective"]
        and turn.get("goal_created_at") == goal["createdAt"]
        and isinstance(turn.get("turn"), str) and turn["turn"].strip()
        and turn.get("automatic_goal_turn") is True
        and type(turn.get("new_user_messages")) is int and turn["new_user_messages"] == 0
    )


def product_context(plan):
    if "product" not in plan:
        return None
    product = plan["product"]
    if not isinstance(product, dict):
        raise ValueError("product must describe the agreed output and current milestone.")
    return {key: required_text(product, key) for key in ("objective", "component", "milestone", "output_effect")}


def assess(plan, observation=None, turn=None, *, project=None):
    """Classify the current boundary. Only a verified scheduler may take over ready work."""
    if not isinstance(plan, dict):
        raise ValueError("Supply an object with the current project decision and execution state.")
    phase = required_text(plan, "phase")
    thread = required_text(plan, "thread")
    work = plan.get("next")
    if not isinstance(work, dict) or work.get("status") not in ("ready", "user", "product_approval", "blocked", "none"):
        raise ValueError("next.status must be ready, user, product_approval, blocked, or none.")
    objective = None
    if work["status"] != "product_approval" or "development_objective" in plan:
        objective = required_text(plan, "development_objective")
    product = product_context(plan)
    gate = None
    next_requirement = None
    if "acceptance" in plan:
        if product is None or project is None:
            raise ValueError("Acceptance evaluation requires the confirmed project and product context.")
        gate = evaluate(project, product, plan["acceptance"])
    promised = plan.get("goal_completion_requirement_ids")
    pending_ids = {row["id"] for row in gate["pending"]} if gate else set()
    if promised is not None:
        known = pending_ids | set(gate["verified"]) | set(gate["deferred"]) if gate else set()
        if (not isinstance(promised, list) or not promised
                or any(not isinstance(item, str) or item not in known for item in promised)
                or len(set(promised)) != len(promised)):
            raise ValueError("Goal completion requirement IDs must be distinct and in the approved baseline.")
    answered = plan.get("answered_decision")
    followed_decision = None
    stale_question = False
    if answered is not None:
        if not isinstance(answered, dict):
            raise ValueError("answered_decision must record the specific decision and authorized next action.")
        decision_id = required_text(answered, "id")
        if answered.get("answered_by") != "researcher" or answered.get("state") not in ("pending", "applied"):
            raise ValueError("An answered reserved decision needs researcher attribution and a pending or applied state.")
        required_text(answered, "evidence")
        if work["status"] in ("user", "none") and work.get("decision_id") == decision_id:
            if answered["state"] == "pending":
                work = {"status": "ready", "action": required_text(answered, "next_action")}
                followed_decision = decision_id
            else:
                stale_question = work["status"] == "user"
    runtime = plan.get("runtime")
    if not isinstance(runtime, dict) or runtime.get("activation") not in ("native", "user", "unavailable"):
        raise ValueError("runtime.activation must be native, user, or unavailable.")
    state, goal = scoped_goal(observation, thread)
    previous_objective = plan.get("previous_objective")
    needs_goal_preparation = False
    goal_requirements_pending = bool(promised and pending_ids.intersection(promised))
    current_goal = bool(state == "active" and goal["objective"] == objective)
    can_select = state in ("absent", "complete") or (state == "unverified" and runtime["activation"] == "unavailable")
    if work["status"] == "none" and pending_ids and (can_select or (current_goal and goal_requirements_pending)):
        next_requirement, selected = eligible_work(
            gate, plan["acceptance"]["progress"], requirement_ids=promised if current_goal else None,
        )
        if selected:
            required_text(work, "completion_evidence")
            work = selected
            if work["status"] == "ready" and not current_goal:
                if goal and goal["objective"] == objective:
                    previous_objective = objective
                if "development_objective" in work:
                    objective = required_text(work, "development_objective")
                elif runtime["activation"] != "unavailable":
                    needs_goal_preparation = True
    matches = bool(goal and goal["objective"] == objective)
    setup = bool(goal and not matches and goal["objective"] == plan.get("setup_objective"))
    kind = ("development" if matches else "setup" if setup else "other") if goal else state
    followup = verified_followup(turn, thread, goal)
    change_needed = work["status"] == "ready" and (state == "absent" or state == "complete")

    def result(decision, action, *, may_end=True, **details):
        outcome = {
            "state": decision, "action": action, "may_end": may_end, "phase": phase,
            "goal_kind": kind, "native_state": state,
            "development_goal_gap": change_needed,
            "development_followup_observed": matches and followup,
            **details,
        }
        if product is not None:
            outcome["product"] = product
        if followed_decision is not None:
            outcome["answered_decision"] = followed_decision
        if gate is not None:
            outcome["acceptance"] = gate
        if next_requirement is not None:
            outcome["next_requirement"] = next_requirement
        return outcome

    if runtime.get("user_stop") is True:
        must_pause = state == "active" and matches
        return result("BLOCKED", "honor_user_stop", may_end=not must_pause, owner="researcher",
                      reason="The researcher stopped development.", resume=required_text(runtime, "resume"))

    if "blocker" in runtime:
        blocker = runtime["blocker"]
        if not isinstance(blocker, dict):
            raise ValueError("runtime.blocker requires reason, owner and resume.")
        return result("BLOCKED", "resolve_runtime_blocker", **{
            key: required_text(blocker, key) for key in ("reason", "owner", "resume")
        })

    if stale_question:
        return result("CONTINUE", "select_next_product_work", may_end=False)

    if work["status"] == "product_approval":
        return result("ASK USER", "get_product_approval", owner="researcher",
                      hold_native_dependent_work=current_goal,
                      request=required_text(work, "action"), expected=required_text(work, "expected"))

    if (state in {"paused", "blocked", "usageLimited", "budgetLimited"} and
            (work["status"] == "ready" or (work["status"] == "none" and gate is not None and not gate["ready"]))):
        return result("BLOCKED", "preserve_native_stop", owner=required_text(runtime, "owner"),
                      reason=f"The native Goal is {state}.", resume=required_text(runtime, "resume"))

    if work["status"] == "none":
        evidence = required_text(work, "completion_evidence")
        if product is not None and (gate is None or not gate["ready"]):
            if state == "active" and matches:
                if goal_requirements_pending:
                    return result("CONTINUE", "select_next_product_work", may_end=False, evidence=evidence)
                return result("CONTINUE", "complete_milestone_goal", may_end=False, evidence=evidence)
            if gate is None:
                return result("CONTINUE", "establish_requirement_baseline", may_end=False, evidence=evidence)
            return result("CONTINUE", "select_next_product_work", may_end=False, evidence=evidence)
        completion_scope = gate["scope"] if gate else "milestone"
        if state == "active" and matches:
            return result("COMPLETE", "complete_native_goal", may_end=False, evidence=evidence,
                          completion_scope=completion_scope)
        action = {"initial_release": "report_release_completion",
                  "final_product": "report_completion", "milestone": "report_milestone_completion"}[completion_scope]
        return result("COMPLETE", action, evidence=evidence, completion_scope=completion_scope)

    if work["status"] == "user":
        return result("ASK USER", "get_user_decision", owner="researcher",
                      hold_native_dependent_work=state == "active" and matches,
                      request=required_text(work, "action"), expected=required_text(work, "expected"))
    if work["status"] == "blocked":
        return result("BLOCKED", "resolve_work_blocker", **{
            key: required_text(work, key) for key in ("reason", "owner", "resume")
        })

    next_work = required_text(work, "action")
    if state == "active" and not matches:
        if setup:
            return result("CONTINUE", "finish_setup_or_work_now", may_end=False, next=next_work)
        return result("ASK USER", "resolve_conflicting_goal", owner="researcher", next=next_work,
                      request="Confirm which objective this conversation should pursue.",
                      expected="The existing active Goal is preserved until the conflict is resolved.")
    if state == "active":
        # An earlier completed setup test can establish the scheduler on this
        # same thread. It cannot establish that this development Goal has run.
        setup_turn = plan.get("verified_setup_followup")
        prior_scheduler = (isinstance(setup_turn, dict) and plan.get("setup_objective") != objective
                           and verified_followup(setup_turn, thread, {
                               "objective": plan.get("setup_objective"),
                               "createdAt": setup_turn.get("goal_created_at"),
                           }) and type(setup_turn.get("goal_created_at")) is int
                           and setup_turn["goal_created_at"] <= goal["createdAt"])
        if followup:
            return result("CONTINUE", "yield_to_native_goal", next=next_work)
        if prior_scheduler:
            return result("CONTINUE", "await_first_native_turn", next=next_work,
                          resume="If the verified scheduler does not start a turn, recheck the Goal in the same Architect conversation.")
        return result("CONTINUE", "work_this_turn", may_end=False, next=next_work)
    if needs_goal_preparation:
        return result("CONTINUE", "prepare_requirement_goal", may_end=False, next=next_work)
    if state == "complete" and not setup and (matches or goal["objective"] != previous_objective):
        return result("CONTINUE", "reconcile_completed_goal", may_end=False, next=next_work)
    if runtime["activation"] == "native":
        if state == "unverified":
            return result("CONTINUE", "read_native_goal", may_end=False, next=next_work)
        return result("CONTINUE", "activate_development_goal", may_end=False, next=next_work,
                      native_request={"objective": objective})
    if runtime["activation"] == "user":
        return result("ASK USER", "activate_in_architect_composer", owner="researcher",
                      request=required_text(runtime, "user_action"), expected=required_text(runtime, "expected"),
                      next=next_work)
    return result("CONTINUE", "work_this_turn", may_end=False, next=next_work)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", help="Current checkpoint-derived local JSON file, or - for stdin")
    parser.add_argument("--project", type=Path, required=True, help="Approved current project root")
    parser.add_argument("--thread", required=True, help="Current Architect thread from the runtime")
    parser.add_argument("--native", type=Path, help="Scoped live Goal response")
    parser.add_argument("--turn", type=Path, help="Scoped observed native follow-up")
    add_binding_arguments(parser)
    args = parser.parse_args()

    def read(path):
        return json.loads(path.read_text(encoding="utf-8")) if path else None

    try:
        plan = json.load(sys.stdin) if args.plan == "-" else read(Path(args.plan))
        if not isinstance(plan, dict) or plan.get("thread") != args.thread:
            raise ValueError("The plan must be for the current Architect thread.")
        project = args.project.resolve(strict=True)
        if not project.is_dir() or plan.get("project_directory") != str(project):
            raise ValueError("The plan must be for the approved project directory.")
        binding, _ = binding_for(project, args, expect_architect=True)
        if binding and file_state(project / BINDING_FILE, binding_bytes(binding)) != "keep":
            raise ValueError("Reconcile the existing project workspace binding before continuing.")
        result = assess(plan, read(args.native), read(args.turn), project=project)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["may_end"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
