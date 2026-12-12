"""Exercise the regression at the point an Architect attempts to end a development turn."""

import json
from pathlib import Path
import subprocess
import sys
from time import time
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "synora" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from check_continuity import assess


THREAD = "synthetic-architect-thread"
SETUP = "Verify the disposable setup."
DEVELOPMENT = "Compare evidence summaries inside delegation."


def receipt(objective, status, *, created=20, thread=THREAD):
    goal = {"threadId": thread, "objective": objective, "status": status, "createdAt": created}
    return {"thread": THREAD, "observed_at": time(), "response": {"result": {"goal": goal if objective else None}}}


def automatic_turn(objective, created=20):
    return {"thread": THREAD, "goal_objective": objective, "goal_created_at": created,
            "turn": "synthetic-auto-turn", "automatic_goal_turn": True, "new_user_messages": 0}


class ContinuityTest(unittest.TestCase):
    def setUp(self):
        self.plan = {
            "thread": THREAD, "mode": 2, "project_directory": str(SCRIPTS.parents[2]),
            "phase": "Scientific design", "development_objective": DEVELOPMENT,
            "setup_objective": SETUP, "runtime": {"activation": "native"},
            "next": {"status": "ready", "action": "Draft the comparison within delegation"},
        }

    def test_setup_complete_with_known_work_cannot_end_on_a_progress_report(self):
        for observed in (receipt(SETUP, "complete"), receipt(None, None)):
            with self.subTest(observed=observed):
                result = assess(self.plan, observed)
                self.assertEqual(result["state"], "CONTINUE")
                self.assertFalse(result["may_end"])
                self.assertTrue(result["development_goal_gap"])
                self.assertEqual(result["action"], "activate_development_goal")
                self.assertEqual(result["native_request"], {"objective": DEVELOPMENT})

    def test_never_claim_followup_for_setup_or_a_different_native_goal(self):
        new_goal = receipt(DEVELOPMENT, "active", created=21)
        self.plan["verified_setup_followup"] = automatic_turn(SETUP)
        before_followup = assess(self.plan, new_goal)
        self.assertTrue(before_followup["may_end"])
        self.assertEqual(before_followup["action"], "await_first_native_turn")
        self.assertFalse(before_followup["development_followup_observed"])
        after_followup = assess(self.plan, new_goal, automatic_turn(DEVELOPMENT, 21))
        self.assertTrue(after_followup["development_followup_observed"])
        stale = assess(self.plan, new_goal, automatic_turn(DEVELOPMENT, 20))
        self.assertFalse(stale["development_followup_observed"])
        manual = assess(self.plan, new_goal,
                        {**automatic_turn(DEVELOPMENT, 21), "new_user_messages": 1})
        self.assertFalse(manual["development_followup_observed"])

    def test_active_goal_without_verified_scheduler_requires_current_work(self):
        result = assess(self.plan, receipt(DEVELOPMENT, "active"))
        self.assertEqual(result["action"], "work_this_turn")
        self.assertFalse(result["may_end"])

    def test_other_goal_or_wrong_thread_cannot_be_replaced_automatically(self):
        other = assess(self.plan, receipt("An unrelated goal", "active"))
        self.assertEqual(other["action"], "resolve_conflicting_goal")
        self.assertEqual(other["state"], "ASK USER")
        closed = assess(self.plan, receipt(DEVELOPMENT, "complete"))
        self.assertEqual(closed["action"], "reconcile_completed_goal")
        self.assertNotIn("native_request", other)
        self.assertNotIn("native_request", closed)
        with self.assertRaisesRegex(ValueError, "another thread"):
            assess(self.plan, receipt(DEVELOPMENT, "active", thread="wrong-thread"))
        past = receipt(None, None)
        past["observed_at"] -= 300
        with self.assertRaisesRegex(ValueError, "current native Goal again"):
            assess(self.plan, past)

    def test_missing_receipt_and_unsupported_activation_do_not_claim_automatic_work(self):
        self.assertEqual(assess(self.plan)["action"], "read_native_goal")
        self.plan["runtime"]["activation"] = "unavailable"
        self.assertFalse(assess(self.plan)["may_end"])
        self.plan["runtime"] = {
            "activation": "user", "user_action": "Submit the prepared Goal in the Architect chat.",
            "expected": "The active Goal appears in that chat.",
        }
        result = assess(self.plan, receipt(None, None))
        self.assertEqual(result["state"], "ASK USER")
        self.assertIn("Architect", result["request"])
        with self.assertRaisesRegex(ValueError, "successful native Goal"):
            assess(self.plan, {"thread": THREAD, "observed_at": time(),
                               "response": {"error": {"code": -1}}})

    def test_user_decision_stop_and_complete_are_distinct(self):
        self.plan["next"] = {"status": "user", "action": "Should visits count as spatial evidence?",
                             "expected": "The answer sets the evidence unit."}
        self.assertEqual(assess(self.plan)["state"], "ASK USER")
        self.assertTrue(assess(self.plan, receipt(DEVELOPMENT, "active"))["hold_native_dependent_work"])
        self.plan["runtime"].update(user_stop=True, resume="Wait for an explicit resume.")
        result = assess(self.plan, receipt(DEVELOPMENT, "active"))
        self.assertEqual(result["action"], "honor_user_stop")
        self.assertFalse(result["may_end"])
        self.assertTrue(assess(self.plan, receipt(DEVELOPMENT, "paused"))["may_end"])
        self.plan["runtime"] = {"activation": "native"}
        self.plan["next"] = {"status": "none", "completion_evidence": "Reviewed design meets the scope."}
        self.assertEqual(assess(self.plan, receipt(DEVELOPMENT, "active"))["action"], "complete_native_goal")
        closed = assess(self.plan, receipt(DEVELOPMENT, "complete"))
        self.assertTrue(closed["may_end"])
        self.assertEqual(closed["completion_scope"], "milestone")

    def test_cli_blocks_a_status_only_exit_in_modes_1_2_and_3(self):
        for mode in (1, 2, 3):
            with self.subTest(mode=mode):
                self.plan["mode"] = mode
                result = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS / "check_continuity.py"), "-", "--thread", THREAD,
                     "--project", self.plan["project_directory"], "--standalone"],
                    input=json.dumps(self.plan), text=True, capture_output=True, timeout=5,
                )
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(json.loads(result.stdout)["state"], "CONTINUE")

    def test_product_proposal_waits_for_assent_even_when_native_activation_is_available(self):
        self.plan.pop("development_objective")
        self.plan["next"] = {
            "status": "product_approval", "action": "Start building the proposed evidence browser?",
            "expected": "Approval authorizes the presented product and release criteria.",
        }
        result = assess(self.plan, receipt(SETUP, "complete"))
        self.assertEqual(result["state"], "ASK USER")
        self.assertEqual(result["action"], "get_product_approval")
        self.assertNotIn("native_request", result)
        self.assertFalse(result["hold_native_dependent_work"])
        self.plan["development_objective"] = DEVELOPMENT
        revised = assess(self.plan, receipt(DEVELOPMENT, "active"))
        self.assertTrue(revised["hold_native_dependent_work"])
        unrelated = assess(self.plan, receipt("Unrelated approved Goal", "active"))
        self.assertFalse(unrelated["hold_native_dependent_work"])

    def test_milestone_completion_cannot_finish_the_product(self):
        self.plan["product"] = {
            "objective": "A searchable evidence website", "component": "Evidence Viewer",
            "milestone": "Verify one result display", "output_effect": "Readers see the limit of the inference",
        }
        self.plan["next"] = {"status": "none", "completion_evidence": "One result display passed review."}
        active = assess(self.plan, receipt(DEVELOPMENT, "active"))
        closed = assess(self.plan, receipt(DEVELOPMENT, "complete"))
        self.assertEqual(active["action"], "complete_milestone_goal")
        self.assertEqual(closed["action"], "establish_requirement_baseline")
        self.assertFalse(closed["may_end"])
        self.assertEqual(closed["product"]["component"], "Evidence Viewer")
        self.plan["product"]["completion_evidence"] = "The website met the agreed product criteria."
        self.assertEqual(assess(self.plan, receipt(DEVELOPMENT, "complete"))["state"], "CONTINUE")

    def test_answered_scientific_decision_unlocks_work_and_preserves_other_holds(self):
        self.plan["next"] = {"status": "user", "decision_id": "display-scope",
                             "action": "Should the view include cross-assay navigation?",
                             "expected": "The answer determines the scope."}
        self.plan["answered_decision"] = {
            "id": "display-scope", "answered_by": "researcher", "state": "pending",
            "evidence": "User chose result search only for the pilot.",
            "next_action": "Implement the searchable result display.",
        }
        result = assess(self.plan, receipt(None, None))
        self.assertEqual(result["state"], "CONTINUE")
        self.assertEqual(result["answered_decision"], "display-scope")
        self.assertEqual(result["next"], "Implement the searchable result display.")
        self.assertFalse(result["may_end"])
        self.plan["next"]["decision_id"] = "dataset-scope"
        self.assertEqual(assess(self.plan, receipt(None, None))["state"], "ASK USER")
        self.plan["next"]["decision_id"] = "display-scope"
        self.plan["answered_decision"]["state"] = "applied"
        self.assertEqual(assess(self.plan, receipt(None, None))["action"], "select_next_product_work")
        self.plan["answered_decision"]["answered_by"] = "design_peers"
        with self.assertRaisesRegex(ValueError, "researcher attribution"):
            assess(self.plan, receipt(None, None))
        self.plan["answered_decision"]["answered_by"] = "researcher"
        self.plan["next"] = {"status": "blocked", "reason": "No write access",
                             "owner": "researcher", "resume": "Provide the approved write scope."}
        self.assertEqual(assess(self.plan, receipt(None, None))["state"], "BLOCKED")
        self.plan["next"] = {"status": "none", "completion_evidence": "A later milestone is done."}
        self.plan["answered_decision"]["state"] = "pending"
        self.assertEqual(assess(self.plan, receipt(None, None))["state"], "COMPLETE")
