"""Decide the Architect's next action using the checkpoint and a scoped runtime observation."""

import argparse
import json
import math
import sys
from pathlib import Path
from time import time

from check_acceptance import eligible_work, evaluate, read_baseline
from check_lifecycle import (
    assess_work, checkpoint_boundary, first_output_state, pause_result, read_work_state, work_holds,
)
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


def bound_requirements(objective, gate):
    marker = f"\nAgreed baseline: {gate['digest']}\nThis milestone addresses:\n"
    _, separator, remainder = objective.partition(marker)
    if not separator:
        return set()
    lines = remainder.split("\n\n", 1)[0].splitlines()
    if not lines or any(not line.startswith("- ") for line in lines):
        return set()
    identifiers = {line[2:] for line in lines}
    known = set(gate["verified"]) | set(gate["deferred"]) | {row["id"] for row in gate["pending"]}
    return identifiers if len(identifiers) == len(lines) and identifiers <= known else set()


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
    baseline = None
    next_requirement = None
    durable = read_work_state(project) if project is not None else None
    has_pause = durable is not None and "pause" in durable
    if "acceptance" in plan and not has_pause:
        if product is None or project is None:
            raise ValueError("Acceptance evaluation requires the confirmed project and product context.")
        gate = evaluate(project, product, plan["acceptance"])
        baseline, digest = read_baseline(project)
        if digest != gate["digest"]:
            raise ValueError("The baseline changed during the boundary check. Read the project state again.")
    promised = plan.get("goal_completion_requirement_ids")
    pending_ids = {row["id"] for row in gate["pending"]} if gate else set()
    if promised is not None and not has_pause:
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
    boundary = plan.get("boundary")
    recorded_boundary = boundary
    implementation_holds = {}
    alignment_stage, slice_ids = None, set()
    if durable is not None or baseline and "lifecycle" in baseline:
        current_digest = gate["digest"] if gate else required_text(durable, "digest")
        supplied = boundary if boundary is not None else {"digest": current_digest, "workspace": str(project)}
        recorded_boundary = checkpoint_boundary(project, current_digest, supplied, current=durable)
    if baseline and "lifecycle" in baseline:
        alignment_stage, slice_ids = first_output_state(project, baseline, gate["digest"], recorded_boundary)
        implementation_holds = work_holds(project, baseline, gate["digest"], recorded_boundary)
    # During slice review, the existing boundary may identify one independent
    # preparation action recorded on the pending requirement. It never widens a Goal.
    if (alignment_stage == "first_output_review_required" and work["status"] in ("ready", "none")
            and work.get("kind", "implementation") == "implementation" and isinstance(boundary, dict)):
        prepared_ids = boundary.get("requirements")
        prepared_kind = boundary.get("kind")
        if (prepared_kind in ("validation", "reversible") and isinstance(prepared_ids, list)
                and len(prepared_ids) == 1 and isinstance(prepared_ids[0], str) and prepared_ids[0] in pending_ids):
            prepared = plan["acceptance"]["progress"].get(prepared_ids[0], {}).get("next")
            if (isinstance(prepared, dict) and prepared.get("status") == "ready"
                    and prepared.get("kind") == prepared_kind):
                required_text(prepared, "action")
                work = prepared
                next_requirement = prepared_ids[0]
    previous_objective = plan.get("previous_objective")
    needs_goal_preparation = False
    current_goal = bool(state == "active" and goal["objective"] == objective)
    native_requirements = bound_requirements(objective, gate) if current_goal and gate else set()
    if native_requirements and promised is not None and set(promised) != native_requirements:
        raise ValueError("Goal completion requirements must match the active native objective.")
    milestone_requirements = native_requirements or promised
    goal_requirements_pending = bool(milestone_requirements and pending_ids.intersection(milestone_requirements))
    can_select = state in ("absent", "complete") or (state == "unverified" and runtime["activation"] == "unavailable")
    if work["status"] == "none" and pending_ids and (can_select or (current_goal and goal_requirements_pending)):
        next_requirement, selected = eligible_work(
            gate, plan["acceptance"]["progress"], requirement_ids=milestone_requirements if current_goal else None,
            implementation_holds=implementation_holds,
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
        if alignment_stage == "first_output_review_required":
            outcome["first_output_review_pending"] = True
        return outcome

    pause = recorded_boundary.get("pause") if isinstance(recorded_boundary, dict) else None
    if pause is not None:
        if (not isinstance(pause, dict) or project is None or recorded_boundary.get("workspace") != str(project)
                or (gate and recorded_boundary.get("digest") != gate["digest"])):
            raise ValueError("Use a project-scoped pause record.")
        if has_pause and pause.get("resume") and "acceptance" in plan and product:
            baseline, digest = read_baseline(project)
            if (digest != recorded_boundary["digest"] or digest != plan["acceptance"].get("approved_digest")
                    or baseline["objective"] != product["objective"]):
                raise ValueError("Reconcile the product and approved digest before resuming.")
        resources = baseline.get("lifecycle", {}).get("resources", {}) if baseline else {}
        paused = pause_result(pause, resources, recorded_boundary, time())
        if ((state == "active" and (matches or setup))
                or (state == "unverified" and runtime["activation"] != "unavailable")):
            paused = "pause_pending"
        elif state == "active" and paused == "resume_ready":
            paused = "reconcile_resume_state"
        if runtime.get("user_stop") is True:
            if pause.get("reason") != "user":
                paused = "pause_pending"
            elif paused != "pause_pending":
                paused = "paused"
        if paused == "resume_ready" and not resources:
            paused = "reconcile_resume_state"
        if paused == "resume_ready" and runtime["activation"] != "unavailable":
            actual_goal = ({"thread": thread, "created_at": goal["createdAt"], "objective": goal["objective"]}
                           if goal else {"thread": thread, "state": "absent"})
            if pause.get("goal") != actual_goal:
                paused = "reconcile_resume_state"
        if paused == "resume_ready":
            paused = (assess_work(project, baseline, recorded_boundary["digest"], boundary)["state"]
                      if isinstance(boundary, dict) else "reconcile_resume_state")
        if paused == "resume_ready":
            return result("CONTINUE", "resume_project", may_end=False)
        return result("BLOCKED", "preserve_project_pause", may_end=paused != "pause_pending",
                      lifecycle_state=paused, reason="Project pause remains in force.",
                      resume="Read back role, worker and continuation states. Resume only under the recorded policy.")
    if runtime.get("user_stop") is True:
        must_pause = state == "active" and (matches or setup)
        return result("BLOCKED", "honor_user_stop", may_end=not must_pause, owner="researcher",
                      lifecycle_state="pause_pending",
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

    work_kind = work.get("kind", "implementation")
    if work["status"] in ("ready", "none") and work_kind == "implementation":
        hold_native = state == "active" and (matches or setup)
        if alignment_stage == "alignment_update_required":
            return result("CONTINUE", "reconcile_product_alignment", may_end=False,
                          hold_native_dependent_work=hold_native,
                          reason="Recover or confirm product alignment before new implementation.")
        if alignment_stage == "first_output_slice_required":
            return result("CONTINUE", "record_first_output_slice", may_end=False,
                          hold_native_dependent_work=hold_native, first_output_requirements=sorted(slice_ids))
        if alignment_stage == "first_output_review_required":
            return result("ASK USER", "review_first_output", may_end=not hold_native,
                          hold_native_dependent_work=hold_native, owner="researcher",
                          request="Show the actual first output beside the approved mock and ask whether they match.",
                          expected="Record the researcher's observed feedback against this baseline and output.")
        proposed_ids = boundary.get("requirements") if isinstance(boundary, dict) else None
        beyond_slice = isinstance(proposed_ids, list) and any(
            isinstance(identifier, str) and identifier not in slice_ids for identifier in proposed_ids
        )
        if alignment_stage == "first_output_build" and (
            work["status"] == "none" or beyond_slice or next_requirement is not None and next_requirement not in slice_ids
        ):
            return result("CONTINUE", "select_first_output_work", may_end=False,
                          hold_native_dependent_work=hold_native, first_output_requirements=sorted(slice_ids))

    if work["status"] == "none":
        evidence = required_text(work, "completion_evidence")
        if implementation_holds.keys() - set(gate["deferred"] if gate else ()):
            return result("BLOCKED", "reconcile_product_acceptance", hold_native_dependent_work=current_goal,
                          reason="Resolve material changes or invalidated feasibility before reporting product completion.")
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
        return result("BLOCKED", "resolve_work_blocker", hold_native_dependent_work=current_goal, **{
            key: required_text(work, key) for key in ("reason", "owner", "resume")
        })

    next_work = required_text(work, "action")
    if state == "active" and not matches and not setup:
        return result("ASK USER", "resolve_conflicting_goal", owner="researcher", next=next_work,
                      request="Confirm which objective this conversation should pursue.",
                      expected="The existing active Goal is preserved until the conflict is resolved.")
    if durable is not None and (baseline is None or "lifecycle" not in baseline):
        return result("CONTINUE", "reconcile_product_lifecycle", may_end=False, next=next_work,
                      hold_native_dependent_work=current_goal)
    if product is not None:
        if gate is None:
            return result("CONTINUE", "establish_requirement_baseline", may_end=False, next=next_work)
        if "lifecycle" not in baseline:
            return result("CONTINUE", "reconcile_product_lifecycle", may_end=False, next=next_work,
                          hold_native_dependent_work=current_goal)
        bound = bound_requirements(objective, gate)
        needs_binding = runtime["activation"] != "unavailable" and work_kind == "implementation"
        if needs_binding and (not bound or next_requirement is not None and next_requirement not in bound):
            return result("CONTINUE", "prepare_requirement_goal", may_end=False, next=next_work,
                          hold_native_dependent_work=current_goal)
        if not isinstance(boundary, dict):
            return result("CONTINUE", "check_work_admission", may_end=False, next=next_work,
                          hold_native_dependent_work=current_goal)
        admission = assess_work(project, baseline, gate["digest"], boundary)
        proposed = set(boundary.get("requirements", []))
        if (boundary.get("kind") != work_kind
                or (needs_binding and proposed != bound)
                or (next_requirement is not None and next_requirement not in proposed)):
            return result("CONTINUE", "check_work_admission", may_end=False, next=next_work,
                          hold_native_dependent_work=current_goal)
        if admission["state"] == "first_output_review_required" and alignment_stage == "first_output_build":
            return result("CONTINUE", "select_first_output_work", may_end=False,
                          hold_native_dependent_work=current_goal, first_output_requirements=sorted(slice_ids))
        if admission["state"] != "ready":
            return result("BLOCKED", "resolve_work_admission", may_end=not current_goal,
                          hold_native_dependent_work=current_goal,
                          lifecycle=admission, next=next_work)
        if work_kind in ("validation", "reversible"):
            if alignment_stage == "first_output_review_required":
                return result("CONTINUE", "work_this_turn", may_end=False, next=next_work,
                              hold_native_dependent_work=current_goal or setup)
            return result("CONTINUE", "work_this_turn", may_end=False, next=next_work)
    if setup and state == "active":
        return result("CONTINUE", "finish_setup_or_work_now", may_end=False, next=next_work)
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
