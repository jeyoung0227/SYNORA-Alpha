"""Reproduce partial startup and correlation failures with scoped evidence."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/synora/scripts/assess_readiness.py"
assess = runpy.run_path(str(SCRIPT))["assess"]


def representative_evidence():
    author = {"session": "codex-chat", "provider": "openai", "model": "gpt-sample"}
    reviewer = {"session": "claude-chat", "provider": "anthropic", "model": "claude-sample"}
    evidence = {
        "workspace": "host-and-worktree",
        "mode": 2,
        "bootstrap": {"entry": "conversation", "checkpoint": "revision-1",
                      "handoff": "import receipt", "workspace_evidence": "scoped registration"},
        "communication": {"answer": "author reply", "decision": "scientific comparison",
                          "visual": "fallback", "visual_evidence": "readable table",
                          "client_view": "chat", "view_evidence": "visible chat composer"},
        "roles": {
            "architect": {**author, "agent": "codex"},
            "coarchitect": {**reviewer, "agent": "claude"},
        },
        "exchange": {"from": author["session"], "to": reviewer["session"],
                     "reply_from": reviewer["session"], "request": "message-1",
                     "reply_to": "message-1", "response": "message-2", "evidence": "matched reads"},
        "review": {"implementer": author, "reviewer": reviewer, "independent": True,
                   "state": "completed", "artifact": "result-r1", "evidence": "attributed review",
                   "coverage": ["domain", "interpretation"]},
        "task": {"reviewer": reviewer["session"], "artifact": "result-r1", "state": "completed",
                 "run": "run-1", "id": "task-1", "dispatch": "dispatch-1", "evidence": "scoped receipt",
                 "request": "message-1", "result": "message-2", "dispatch_state": "settled",
                 "completion": "worker_done"},
        "goal": {"session": author["session"], "state": "active", "id": "goal-1",
                 "run": "run-1", "after_task": "task-1", "after_dispatch": "dispatch-1",
                 "activation": "status read", "continuation": "next action"},
        "permissions": {},
    }
    for key, role in evidence["roles"].items():
        role.update(workspace=evidence["workspace"], checkpoint="revision-1", registered=True, persistent=True,
                    surface="structured_chat", evidence=f"{key} registration",
                    client_view="chat", view_evidence=f"{key} client chat composer",
                    sidebar="observed", sidebar_evidence=f"{key} tab in the project tree")
        evidence["permissions"][key] = {
            "session": role["session"], "startup": "confirmed before work",
            "allowed": "approved file read", "refused": "out-of-scope file refused",
            "external": "not_required",
        }
    return evidence


class ReadinessTest(unittest.TestCase):
    def test_registered_roles_and_readable_terminal_table_leave_chat_pending(self):
        evidence = representative_evidence()
        evidence["roles"]["architect"].update(surface="terminal_backed_chat", client_view="terminal")
        evidence["communication"].update(client_view="terminal", visual="rendered")
        report = assess(evidence)
        self.assertTrue(report["collaboration"]["registered_roles"])
        self.assertTrue(report["collaboration"]["task_completed"])
        self.assertEqual(report["checks"]["goal"]["state"], "ready")
        self.assertEqual(report["checks"]["communication"]["state"], "pending")
        self.assertEqual(report["checks"]["collaboration"]["state"], "pending")

    def test_workspace_file_preview_does_not_verify_chat_delivery(self):
        evidence = representative_evidence()
        evidence["communication"]["visual"] = "workspace_preview"
        report = assess(evidence)
        self.assertEqual(report["checks"]["communication"]["state"], "pending")
        self.assertEqual(report["visual"], "unverified")

    def test_ready_is_evidence_based_and_does_not_depend_on_mode(self):
        for mode in (1, 2, 3):
            with self.subTest(mode=mode):
                evidence = representative_evidence()
                evidence["mode"] = mode
                report = assess(evidence)
                self.assertEqual(report["readiness"], "ready")
                self.assertEqual(report["mode"], mode)
                self.assertEqual(report["visual"], "fallback")
                self.assertTrue(report["collaboration"]["sidebar_confirmed"])

    def test_only_new_orca_projects_require_observed_sidebar_for_both_roles(self):
        evidence = representative_evidence()
        del evidence["roles"]["coarchitect"]["sidebar_evidence"]
        new_project = assess(evidence)
        self.assertTrue(new_project["collaboration"]["conversational_roles"])
        self.assertFalse(new_project["collaboration"]["sidebar_confirmed"])
        self.assertTrue(new_project["collaboration"]["sidebar_required"])
        self.assertEqual(new_project["checks"]["collaboration"]["state"], "pending")
        self.assertEqual(new_project["integration_verification"], "incomplete")
        for profile in ("existing_project", "other_runtime"):
            with self.subTest(profile=profile):
                evidence["profile"] = profile
                report = assess(evidence)
                self.assertFalse(report["collaboration"]["sidebar_required"])
                self.assertFalse(report["collaboration"]["sidebar_confirmed"])
                self.assertEqual(report["checks"]["collaboration"]["state"], "ready")

    def test_wrong_workspace_or_checkpoint_cannot_establish_role(self):
        for field, wrong in (("workspace", "base-repo"), ("checkpoint", "old-revision")):
            with self.subTest(field=field):
                evidence = representative_evidence()
                evidence["roles"]["coarchitect"][field] = wrong
                report = assess(evidence)
                self.assertEqual(report["readiness"], "incomplete")
                self.assertFalse(report["collaboration"]["registered_roles"])
                self.assertEqual(report["checks"]["permissions"]["state"], "pending")

    def test_same_model_and_interrupted_reviews_do_not_pass_collaboration(self):
        evidence = representative_evidence()
        evidence["review"]["reviewer"] = {
            **evidence["review"]["implementer"], "session": "gpt-subagent",
        }
        report = assess(evidence)
        self.assertEqual(report["collaboration"]["review_kind"], "same_model_review")
        self.assertFalse(report["collaboration"]["required_review"])
        self.assertEqual(report["checks"]["collaboration"]["state"], "pending")

        evidence = representative_evidence()
        evidence["review"]["state"] = "interrupted"
        evidence["task"]["completion"] = "stop_event"
        self.assertEqual(assess(evidence)["checks"]["permissions"]["state"], "ready")
        self.assertEqual(assess(evidence)["checks"]["collaboration"]["state"], "pending")

    def test_goal_requires_the_architect_thread_and_follow_up_from_the_task(self):
        for field in ("session", "run", "after_task", "after_dispatch", "continuation", "state"):
            with self.subTest(field=field):
                evidence = representative_evidence()
                evidence["goal"][field] = ""
                report = assess(evidence)
                self.assertEqual(report["checks"]["goal"]["state"], "pending")
                self.assertEqual(report["checks"]["collaboration"]["state"], "ready")

    def test_completed_goal_preserves_integration_verification(self):
        evidence = representative_evidence()
        evidence["goal"]["state"] = "complete"
        report = assess(evidence)
        self.assertEqual(report["goal"]["lifecycle_state"], "complete")
        self.assertTrue(report["goal"]["continuation_observed"])
        self.assertTrue(report["goal"]["capability_verified"])
        self.assertEqual(report["integration_verification"], "verified")
        self.assertEqual(report["checks"]["goal"]["state"], "pending")
        self.assertEqual(report["readiness"], "incomplete")

        evidence["goal"]["continuation"] = ""
        without_continuation = assess(evidence)
        self.assertFalse(without_continuation["goal"]["capability_verified"])
        self.assertEqual(without_continuation["integration_verification"], "incomplete")

    def test_supplied_codex_receipt_must_match_thread_goal_instance_and_status(self):
        evidence = representative_evidence()
        evidence["goal"].update(thread="test-codex-thread", created_at=100, state="complete")
        receipt = {"threadId": "test-codex-thread", "createdAt": 100, "status": "complete"}
        self.assertTrue(assess(evidence, codex_goal={"goal": receipt})["goal"]["receipt_correlated"])
        for field, value in (("threadId", "another-thread"), ("createdAt", 99), ("status", "active")):
            with self.subTest(field=field):
                report = assess(evidence, codex_goal={"goal": {**receipt, field: value}})
                self.assertFalse(report["goal"]["receipt_correlated"])
                self.assertFalse(report["goal"]["capability_verified"])

    def test_registration_or_delivery_alone_does_not_establish_collaboration(self):
        evidence = representative_evidence()
        evidence["roles"]["coarchitect"]["persistent"] = False
        evidence["exchange"]["response"] = evidence["exchange"]["request"]
        report = assess(evidence)
        self.assertTrue(report["collaboration"]["registered_roles"])
        self.assertFalse(report["collaboration"]["persistent_roles"])
        self.assertFalse(report["collaboration"]["round_trip"])
        self.assertEqual(report["checks"]["collaboration"]["state"], "pending")

    def test_verified_artifact_can_complete_without_native_worker_done(self):
        evidence = representative_evidence()
        evidence["task"]["completion"] = "verified_artifact"
        self.assertTrue(assess(evidence)["collaboration"]["task_completed"])
        evidence["task"]["artifact"] = "another-revision"
        self.assertFalse(assess(evidence)["collaboration"]["task_completed"])

    def test_supervised_review_needs_settlement_and_the_correlated_reply(self):
        evidence = representative_evidence()
        task = evidence["task"]
        task.update(completion="verified_artifact", dispatch_state="active")
        self.assertFalse(assess(evidence)["collaboration"]["task_completed"])
        task["dispatch_state"] = "fenced"
        self.assertTrue(assess(evidence)["collaboration"]["task_completed"])
        task["result"] = "earlier-response"
        report = assess(evidence)
        self.assertFalse(report["collaboration"]["task_completed"])
        self.assertEqual(report["checks"]["goal"]["state"], "pending")

    def test_exact_orca_transcript_rejects_a_reply_from_another_task(self):
        evidence = representative_evidence()
        request = {"role": "user", "blocks": [{"type": "text", "text": "Your task ID is: task-1"}]}
        reply = {"id": "message-2", "role": "assistant",
                 "blocks": [{"type": "text", "text": "The reported coverage omits a valid complete pair."}]}
        next_request = {"role": "user", "blocks": [{"type": "text", "text": "Your task ID is: task-2"}]}
        transcript = {"dispatchId": "dispatch-1", "provider": "claude", "source": "transcript",
                      "sourceExact": True, "transcript": {"messages": [request, reply]}}
        self.assertTrue(assess(evidence, transcript)["collaboration"]["task_completed"])
        transcript["projection"] = {"runId": "run-1", "taskId": "task-1", "dispatchId": "dispatch-1"}
        self.assertTrue(assess(evidence, transcript)["collaboration"]["task_completed"])
        transcript["projection"]["runId"] = "another-run"
        self.assertFalse(assess(evidence, transcript)["collaboration"]["transcript_correlated"])
        transcript["projection"]["runId"] = "run-1"
        for messages in ([reply, request], [request, next_request, reply]):
            with self.subTest(messages=messages):
                transcript["transcript"]["messages"] = messages
                report = assess(evidence, transcript)
                self.assertFalse(report["collaboration"]["transcript_correlated"])
                self.assertEqual(report["checks"]["goal"]["state"], "pending")

    def test_orca_task_inventory_must_confirm_one_completed_task_in_the_same_run(self):
        evidence = representative_evidence()
        task = {"id": "task-1", "status": "completed"}
        inventory = {"runId": "run-1", "tasks": [{"id": "another-task", "status": "ready"}, task]}
        report = assess(evidence, orca_tasks=inventory)
        self.assertTrue(report["collaboration"]["task_completion_confirmed"])
        self.assertTrue(report["goal"]["continuation_observed"])
        for result in (
            {**inventory, "runId": "another-run"},
            {**inventory, "tasks": [{**task, "status": "dispatched"}]},
            {**inventory, "tasks": [task, task]},
            {**inventory, "tasks": []},
        ):
            with self.subTest(result=result):
                report = assess(evidence, orca_tasks=result)
                self.assertFalse(report["collaboration"]["task_completion_confirmed"])
                self.assertFalse(report["collaboration"]["task_completed"])
                self.assertFalse(report["goal"]["capability_verified"])

    def test_release_check_requires_correlated_runtime_records_and_a_later_turn(self):
        evidence = representative_evidence()
        evidence["goal"].update(thread="test-codex-thread", created_at_ms=1000, state="complete")
        transcript = {"dispatchId": "dispatch-1", "provider": "claude", "source": "transcript",
                      "sourceExact": True, "transcript": {"messages": [
            {"role": "user", "blocks": [{"type": "text", "text": "Your task ID is: task-1"}]},
            {"role": "assistant", "id": "message-2", "blocks": [{"type": "text", "text": "Review"}]},
        ]}}
        tasks = {"runId": "run-1", "tasks": [{"id": "task-1", "status": "completed"}]}
        goal = {"thread_id": "test-codex-thread", "goal_id": "goal-1", "created_at_ms": 1000,
                "status": "complete"}
        continuation = {"thread": "test-codex-thread", "native_goal_id": "goal-1", "run": "run-1",
                        "task": "task-1", "dispatch": "dispatch-1", "review_reply": "message-2",
                        "turn": "turn-2", "completion_unix": 30, "native_turn_started": 31,
                        "answer_written": 32, "scheduler_context_observed": True, "new_user_messages": 0}
        report = assess(evidence, transcript, goal, orca_tasks=tasks,
                        codex_continuation=continuation, release_check=True)
        self.assertEqual(report["runtime_verification"]["state"], "verified")
        self.assertEqual(report["goal"]["lifecycle_state"], "complete")

        summary = assess(evidence, release_check=True)
        self.assertEqual(summary["integration_verification"], "verified")
        self.assertEqual(summary["runtime_verification"]["state"], "incomplete")
        for key, wrong in (("native_turn_started", 29), ("dispatch", "other-dispatch"),
                           ("new_user_messages", 1), ("scheduler_context_observed", False)):
            with self.subTest(key=key):
                report = assess(evidence, transcript, goal, orca_tasks=tasks,
                                codex_continuation={**continuation, key: wrong}, release_check=True)
                self.assertEqual(report["runtime_verification"]["state"], "incomplete")

    def test_cli_release_check_fails_when_runtime_inputs_are_missing(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "-", "--release-check"],
            input=json.dumps(representative_evidence()), capture_output=True, text=True, timeout=5,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["runtime_verification"]["state"], "incomplete")

    def test_cli_reports_partial_readiness_without_starting_anything(self):
        evidence = representative_evidence()
        evidence["roles"]["coarchitect"]["surface"] = "terminal"
        evidence["exchange"]["reply_to"] = "stale-request"
        evidence["issues"] = {"collaboration": {
            "state": "recovering", "evidence": "terminal fallback",
            "next": "verify the protected conversation route",
        }}
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "-"], input=json.dumps(evidence),
            capture_output=True, text=True, check=True, timeout=5,
        )
        report = json.loads(result.stdout)
        self.assertEqual(report["mode"], 2)
        self.assertEqual(report["readiness"], "incomplete")
        self.assertEqual(report["checks"]["collaboration"]["state"], "recovering")
        self.assertFalse(report["collaboration"]["round_trip"])
        self.assertFalse(report["collaboration"]["conversational_roles"])
