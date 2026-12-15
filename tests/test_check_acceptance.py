"""Regression checks for evidence-based product completion and milestone handoff."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "synora" / "scripts"))
from check_acceptance import read_baseline
from check_continuity import assess
from prepare_goal import prepare_goal
from test_check_lifecycle import boundary_fixture, first_output_receipt, lifecycle_fixture, record_work_state


def requirement(key, checks, depends_on=()):
    return {
        "id": key, "component": key, "criterion": f"Deliver {key}.",
        "reason": "Readers need traceable observations.", "intent": "Separate observations from interpretation.",
        "requires": checks, "depends_on": list(depends_on), "researcher_visible": key == "delivery",
    }


class ProductAcceptanceTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix="synora-acceptance-")
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve()
        self.baseline = {
            "release": "pilot1", "scope": "initial_release", "objective": "Deliver the evidence website.",
            "approved_by": "researcher", "approval": "Recorded Charter acceptance",
            "requirements": [
                requirement("index", {"function": "release", "data": "synthetic"}),
                requirement("delivery", {"access": "release", "independent": "release"}, ("index",)),
            ],
        }
        self.baseline["lifecycle"] = lifecycle_fixture(self.project, ["delivery"])
        self.plan = {
            "thread": "architect", "phase": "Scientific product", "development_objective": "Finish index",
            "product": {"objective": self.baseline["objective"], "component": "index",
                        "milestone": "Finish index", "output_effect": "Readers find evidence."},
            "next": {"status": "none", "completion_evidence": "The bounded task finished."},
            "runtime": {"activation": "native"},
        }
        self.write_baseline()

    def write_baseline(self, approve=True):
        checkpoint = self.project / "SYNORA.md"
        checkpoint.write_text("```synora-acceptance\n" + json.dumps(self.baseline) + "\n```\n", encoding="utf-8")
        digest = read_baseline(self.project)[1]
        output = first_output_receipt(self.project, self.baseline["lifecycle"]["mock"], digest, reviewed=True)
        record_work_state(self.project, digest, first_output=output)
        if approve:
            self.plan["acceptance"] = {"approved_digest": digest, "progress": {}}

    def sample(self, name, scope):
        receipt = self.project / (name + ".txt")
        receipt.write_text("Observed test for " + name, encoding="utf-8")
        artifact = self.project / (name + ".html")
        artifact.write_text("Delivered sample artifact " + name, encoding="utf-8")
        return {"scope": scope, "receipt": receipt.name, "sha256": sha256(receipt.read_bytes()).hexdigest(),
                "artifacts": {artifact.name: sha256(artifact.read_bytes()).hexdigest()}}

    def state(self, *, status="complete"):
        native = {"thread": "architect", "observed_at": time(), "response": {"result": {"goal": {
            "threadId": "architect", "objective": self.plan["development_objective"], "status": status, "createdAt": 10,
        }}}}
        return assess(self.plan, native, project=self.project)

    def full_evidence(self):
        return {
            "index": {"status": "verified", "evidence": {
                "function": self.sample("interface", "release"), "data": self.sample("coverage", "synthetic")}},
            "delivery": {"status": "verified", "implementer": "architect",
                         "evidence": {"access": self.sample("browser", "release"),
                                      "independent": {**self.sample("review", "release"), "reviewer": "another role"},
                                      "mock_alignment": {
                                          **self.sample("alignment", "release"), "outcome": "aligned",
                                          "baseline": self.plan["acceptance"]["approved_digest"],
                                          "mock_sha256": self.baseline["lifecycle"]["mock"]["sha256"],
                                          "reviewed_by": "researcher", "review": "Final comparison decision",
                                      }}},
        }

    def test_prototype_cannot_close_release_and_ready_data_wins(self):
        index = {
            "status": "verified", "evidence": {"function": self.sample("prototype", "prototype")},
            "next": {"status": "ready", "action": "Collect the agreed rows.", "development_objective": "Build coverage"},
        }
        self.plan["acceptance"]["progress"]["index"] = index
        unbound = self.state()
        self.assertEqual(unbound["action"], "prepare_requirement_goal")
        self.assertNotIn("native_request", unbound)
        digest = self.plan["acceptance"]["approved_digest"]
        index["next"]["development_objective"] = (
            f"Build coverage\n\nAgreed baseline: {digest}\nThis milestone addresses:\n- delivery"
        )
        self.assertEqual(self.state()["action"], "prepare_requirement_goal")
        boundary = boundary_fixture(self.project, digest, ["index"])
        prepared = prepare_goal(self.project, {
            "goal_kind": "product", "outcome": "Build coverage", "scope": ["Collect the agreed rows."],
            "done_when": ["Coverage is verified."], "limits": "Local test only.",
            "product": self.plan["product"], "acceptance_digest": self.plan["acceptance"]["approved_digest"],
            "requirement_ids": ["index"], "boundary": boundary,
        })
        index["next"]["development_objective"] = prepared["native_request"]["objective"]
        self.plan["boundary"] = boundary
        state = self.state()
        self.assertEqual(state["action"], "activate_development_goal")
        self.assertEqual(state["next_requirement"], "index")
        self.assertEqual(state["native_request"], prepared["native_request"])
        self.assertFalse(state["may_end"])
        self.assertEqual(state["acceptance"]["pending"][0]["missing_checks"], ["function", "data"])

    def test_release_needs_current_artifacts_and_distinct_reviewer(self):
        progress = self.full_evidence()
        self.plan["acceptance"]["progress"] = progress
        done = self.state()
        self.assertEqual(done["action"], "report_release_completion")
        self.assertEqual(done["completion_scope"], "initial_release")
        progress["delivery"]["evidence"]["independent"]["reviewer"] = "architect"
        self.assertFalse(self.state()["acceptance"]["ready"])
        progress["delivery"]["evidence"]["independent"]["reviewer"] = "another role"
        (self.project / "coverage.html").write_text("Changed after the review.", encoding="utf-8")
        waiting = self.state()["acceptance"]
        self.assertFalse(waiting["ready"])
        self.assertEqual({p["id"] for p in waiting["pending"]}, {"index", "delivery"})

    def test_baseline_edits_and_unapproved_deferrals_do_not_pass(self):
        self.plan["acceptance"]["progress"] = self.full_evidence()
        self.plan["acceptance"]["progress"]["delivery"] = {"status": "explicitly_deferred"}
        self.assertFalse(self.state()["acceptance"]["ready"])
        self.baseline["deferrals"] = {"delivery": {"approved_by": "researcher", "reason": "New agreed order.",
                                                  "decision": "Researcher decision 2", "target_release": "pilot2"}}
        self.baseline["requirements"][0]["researcher_visible"] = True
        self.baseline["lifecycle"]["mock"].update(first_output_requirement="index", requirement_ids=["index", "delivery"])
        self.write_baseline(approve=False)
        with self.assertRaisesRegex(ValueError, "differs"):
            self.state()
        self.plan["acceptance"]["approved_digest"] = read_baseline(self.project)[1]
        self.assertEqual(self.state()["acceptance"]["deferred"], ["delivery"])

    def test_waiting_decision_yields_to_an_independent_ready_requirement(self):
        self.baseline["requirements"].append(requirement("sources", {"data": "synthetic"}))
        self.write_baseline()
        self.plan["acceptance"]["progress"] = {
            "index": {"status": "blocked", "next": {
                "status": "user", "action": "Choose a scientific display rule.", "expected": "Fix display intent."}},
            "sources": {"status": "designed", "next": {"status": "ready", "action": "Review independent sources."}},
        }
        state = self.state()
        self.assertEqual(state["action"], "prepare_requirement_goal")
        self.assertEqual(state["next_requirement"], "sources")
        self.plan["runtime"]["activation"] = "unavailable"
        self.plan["boundary"] = boundary_fixture(self.project, self.plan["acceptance"]["approved_digest"], ["sources"])
        manual = assess(self.plan, project=self.project)
        self.assertEqual(manual["action"], "work_this_turn")
        self.assertEqual(manual["next_requirement"], "sources")

    def test_finished_task_cannot_close_goal_that_promises_remaining_requirements(self):
        digest = self.plan["acceptance"]["approved_digest"]
        self.plan["development_objective"] = (
            f"Finish index\n\nAgreed baseline: {digest}\nThis milestone addresses:\n- index\n- delivery"
        )
        self.plan["boundary"] = boundary_fixture(self.project, digest, ["index", "delivery"])
        self.plan["acceptance"]["progress"]["index"] = {
            "status": "implemented", "evidence": {"function": self.sample("prototype", "prototype")},
        }
        state = self.state(status="active")
        self.assertEqual(state["action"], "select_next_product_work")
        self.assertFalse(state["may_end"])

        self.plan["acceptance"]["progress"]["index"]["next"] = {
            "status": "ready", "action": "Build and verify the agreed index.", "development_objective": "Build index",
        }
        state = self.state(status="active")
        self.assertEqual(state["action"], "work_this_turn")
        self.assertEqual(state["next_requirement"], "index")
        self.assertEqual(state["goal_kind"], "development")
        self.assertNotIn("native_request", state)

        self.plan["goal_completion_requirement_ids"] = ["index"]
        with self.assertRaisesRegex(ValueError, "match the active native objective"):
            self.state(status="active")
        del self.plan["goal_completion_requirement_ids"]

        self.plan["acceptance"]["progress"] = self.full_evidence()
        self.assertEqual(self.state(status="active")["action"], "complete_native_goal")

