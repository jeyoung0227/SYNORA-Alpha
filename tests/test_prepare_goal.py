"""Check the Goal request rendered from an agreed project outcome."""

import json
from hashlib import sha256
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from test_check_lifecycle import boundary_fixture, first_output_receipt, lifecycle_fixture, record_work_state


ROOT = Path(__file__).resolve().parents[1]
PREPARE_GOAL = ROOT / "skills/synora/scripts/prepare_goal.py"


class PrepareGoalTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="synora-goal-", dir=ROOT)
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name)
        self.agreement = {
            "outcome": "Deliver the agreed garden-log prototype.",
            "scope": ["Build the agreed local intake flow.", "Verify saving and reopening an entry."],
            "done_when": ["The sample entry survives a restart and the local tests pass."],
            "limits": "One independent review and no new costs.",
        }

    def render(self):
        return subprocess.run(
            [sys.executable, "-B", str(PREPARE_GOAL), str(self.project), "--standalone", "--agreement", "-"],
            input=json.dumps(self.agreement), capture_output=True, text=True, timeout=5,
        )

    def test_each_mode_prepares_a_bounded_goal_without_writing_project_files(self):
        for mode in (None, 1, 2, 3):
            with self.subTest(mode=mode):
                if mode is not None:
                    self.agreement["mode"] = mode
                result = self.render()
                self.assertEqual(result.returncode, 0, result.stderr)
                plan = json.loads(result.stdout)
                self.assertEqual(plan["mode"], mode or 2)
                self.assertEqual(set(plan["native_request"]), {"objective"})
                objective = plan["native_request"]["objective"]
                for item in (str(self.project), self.agreement["outcome"],
                             *self.agreement["scope"], *self.agreement["done_when"],
                             self.agreement["limits"]):
                    self.assertIn(item, objective)
                self.assertEqual(list(self.project.iterdir()), [])

    def test_mode_metadata_does_not_change_the_persisted_objective(self):
        native_requests = []
        for mode in (1, 2, 3):
            self.agreement["mode"] = mode
            result = self.render()
            self.assertEqual(result.returncode, 0, result.stderr)
            native_requests.append(json.loads(result.stdout)["native_request"])
        self.assertEqual(native_requests, [native_requests[0]] * 3)

    def test_product_context_without_approved_digest_is_rejected(self):
        self.agreement["product"] = {
            "objective": "An evidence website", "component": "Evidence Viewer",
            "output_effect": "Readers can trace the source of a measurement",
        }
        result = self.render()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("acceptance_digest", result.stderr)

    def test_explicit_product_goal_cannot_use_a_generic_agreement(self):
        self.agreement["goal_kind"] = "product"
        result = self.render()
        self.assertEqual(result.returncode, 1)
        self.assertIn("product must describe", result.stderr)

    def test_goal_carries_domain_work_without_assuming_orca(self):
        self.agreement["scope"] = ["Compare summaries using the delegated interpretation limits."]
        self.agreement["done_when"] = ["An independent reviewer verifies the claims in the report."]
        objective = json.loads(self.render().stdout)["native_request"]["objective"]
        self.assertIn("research, challenge and refine choices within delegation", objective)
        self.assertIn("design peers", objective)
        self.assertIn("reserved matters", objective)
        self.assertIn("independent evidence", objective)
        self.assertIn(self.agreement["done_when"][0], objective)
        self.assertNotIn("Orca", objective)

    def test_product_goal_requires_the_exact_approved_baseline_and_requirement_ids(self):
        baseline = {
            "objective": "Deliver the evidence website.", "release": "first", "scope": "initial_release",
            "approved_by": "researcher", "approval": "Researcher approved product proposal 2.",
            "requirements": [{
                "id": "index", "component": "Index", "criterion": "Find records by source.",
                "reason": "Readers need traceable observations.", "intent": "Show the source of each result.",
                "requires": {"function": "release"}, "researcher_visible": True,
            }],
        }
        checkpoint = self.project / "SYNORA.md"
        checkpoint.write_text("```synora-acceptance\n" + json.dumps(baseline) + "\n```\n")
        digest = sha256(json.dumps(baseline, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.assertIn("Specify goal_kind", self.render().stderr)
        self.agreement["goal_kind"] = "setup"
        self.assertEqual(self.render().returncode, 0)
        self.agreement["goal_kind"] = "product"
        self.agreement.update(
            product={"objective": baseline["objective"], "component": "Index", "output_effect": "Show sources."},
            acceptance_digest=digest, requirement_ids=["index"],
        )
        self.assertIn("lifecycle", self.render().stderr)
        baseline["lifecycle"] = lifecycle_fixture(self.project, ["index"])
        checkpoint.write_text("```synora-acceptance\n" + json.dumps(baseline) + "\n```\n")
        digest = sha256(json.dumps(baseline, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.agreement.update(acceptance_digest=digest, boundary=boundary_fixture(self.project, digest, ["index"]))
        output = first_output_receipt(self.project, baseline["lifecycle"]["mock"], digest, reviewed=True)
        record_work_state(self.project, digest, first_output=output)
        result = self.render()
        self.assertEqual(result.returncode, 0, result.stderr)
        objective = json.loads(result.stdout)["native_request"]["objective"]
        self.assertIn(digest, objective)
        for value in self.agreement["product"].values():
            self.assertIn(value, objective)
        self.agreement["requirement_ids"] = ["unapproved"]
        self.assertIn("approved baseline", self.render().stderr)
        self.agreement["requirement_ids"] = ["index"]
        baseline["approval"] = "A different draft."
        checkpoint.write_text("```synora-acceptance\n" + json.dumps(baseline) + "\n```\n")
        self.assertIn("match the approved product", self.render().stderr)

    def test_unbounded_or_invalid_agreements_are_rejected(self):
        for override in ({"limits": " "}, {"done_when": []}, {"scope": [" "]},
                         {"mode": True}, {"mode": 4}, {"outcome": "a" * 4001}):
            with self.subTest(override=tuple(override)):
                original = self.agreement
                self.agreement = {**original, **override}
                result = self.render()
                self.agreement = original
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(result.stdout)
                self.assertEqual(list(self.project.iterdir()), [])

    def test_recognizable_credential_is_refused_without_echo(self):
        token = "ghp_" + "FAKEFAKEFAKEFAKE"
        self.agreement["limits"] = f"Do not use this credential {token}"
        result = self.render()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Remove token or private-key material", result.stderr)
        self.assertNotIn(token, result.stdout + result.stderr)
