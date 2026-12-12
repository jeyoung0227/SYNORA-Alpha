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


def requirement(key, checks, depends_on=()):
    return {
        "id": key, "component": key, "criterion": f"Deliver {key}.",
        "reason": "Readers need traceable observations.", "intent": "Separate observations from interpretation.",
        "requires": checks, "depends_on": list(depends_on),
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
        if approve:
            self.plan["acceptance"] = {"approved_digest": read_baseline(self.project)[1], "progress": {}}

    def sample(self, name, scope):
        receipt = self.project / (name + ".txt")
        receipt.write_text("Observed test for " + name, encoding="utf-8")
        artifact = self.project / (name + ".html")
        artifact.write_text("Delivered sample artifact " + name, encoding="utf-8")
        return {"scope": scope, "receipt": receipt.name, "sha256": sha256(receipt.read_bytes()).hexdigest(),
                "artifacts": {artifact.name: sha256(artifact.read_bytes()).hexdigest()}}

    def state(self, *, status="complete"):
        native = {"thread": "architect", "observed_at": time(), "response": {"result": {"goal": {
            "threadId": "architect", "objective": "Finish index", "status": status, "createdAt": 10,
        }}}}
        return assess(self.plan, native, project=self.project)

    def full_evidence(self):
        return {
            "index": {"status": "verified", "evidence": {
                "function": self.sample("interface", "release"), "data": self.sample("coverage", "synthetic")}},
            "delivery": {"status": "verified", "implementer": "architect",
                         "evidence": {"access": self.sample("browser", "release"),
                                      "independent": {**self.sample("review", "release"), "reviewer": "another role"}}},
        }

    def test_prototype_cannot_close_release_and_ready_data_wins(self):
        self.plan["acceptance"]["progress"]["index"] = {
            "status": "verified", "evidence": {"function": self.sample("prototype", "prototype")},
            "next": {"status": "ready", "action": "Collect the agreed rows.", "development_objective": "Build coverage"},
        }
        state = self.state()
        self.assertEqual(state["action"], "activate_development_goal")
        self.assertEqual(state["next_requirement"], "index")
        self.assertEqual(state["native_request"]["objective"], "Build coverage")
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
        manual = assess(self.plan, project=self.project)
        self.assertEqual(manual["action"], "work_this_turn")
        self.assertEqual(manual["next_requirement"], "sources")
    def test_finished_task_cannot_close_goal_that_promises_remaining_requirements(self):
        self.plan["goal_completion_requirement_ids"] = ["index", "delivery"]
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

        self.plan["acceptance"]["progress"] = self.full_evidence()
        self.assertEqual(self.state(status="active")["action"], "complete_native_goal")

