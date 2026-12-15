"""Synthetic lifecycle, project admission, acceptance and pause regressions."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import time
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "synora" / "scripts"))
from check_acceptance import read_baseline, eligible_work, evaluate
from check_continuity import assess
from check_lifecycle import assess_work
from prepare_goal import prepare_goal


def file_hash(project, name, text):
    (project / name).write_text(text, encoding="utf-8")
    return sha256((project / name).read_bytes()).hexdigest()


def lifecycle_fixture(project, mock_ids):
    return {
        "mock": {"path": "mock.md", "sha256": file_hash(project, "mock.md", "Illustrative browser workflow"),
                 "approved_by": "researcher", "approval": "Decision 1, mock revision B",
                 "intent": "Keep observations and interpretations separate.", "workflow": "Open the evidence view.",
                 "interpretation": "Observation with its recorded limit.", "assumptions": "All mock rows are synthetic.",
                 "requirement_ids": mock_ids, "form": "rendered", "first_output_requirement": mock_ids[0],
                 "alignment": {"path": "alignment.md",
                               "sha256": file_hash(project, "alignment.md", "Scope, examples and reviewed predictions")}},
        "dependencies": {},
        "resources": {
            "approved_by": "researcher", "approval": "Decision 2, one bounded batch.",
            "pace": "Small batches", "reset_policy": "Review each tranche.", "control": "manual", "auto_resume": False,
            "accounts": {"codex": {"provider": "OpenAI", "plan": "Subscription", "funding": "subscription",
                                   "reset": "Manual tranche renewal",
                                   "windows": {"batch": {"metric": "units", "cap": 10, "reserve": 1}}}},
        },
    }


def boundary_fixture(project, digest, ids, now=None):
    return {"workspace": str(project), "digest": digest, "requirements": ids, "kind": "implementation",
            "estimates": {"codex": {"batch": 2}}, "reservations": {},
            "observations": {"codex": {"batch": {"source": "ledger", "used": 5, "cycle": "batch-1",
                                                 "observed_at": time() if now is None else now}}}}


def first_output_receipt(project, mock, digest, *, reviewed):
    evidence = {"baseline": digest, **release_receipt(project, "first-output")}
    contents = {"baseline": digest, "requirement": mock["first_output_requirement"],
                "artifacts": evidence["artifacts"]}
    if reviewed:
        contents["review"] = {"approved_by": "researcher", "approval": "Decision 3, compare first output",
                              "outcome": "aligned"}
    evidence["sha256"] = file_hash(project, evidence["receipt"], json.dumps(contents))
    return evidence


def record_work_state(project, digest, **details):
    path = project / "SYNORA.md"
    existing = path.read_text(encoding="utf-8").partition("\n```synora-lifecycle\n")[0]
    state = {"digest": digest, "reservations": {}, **details}
    if state.get("first_output") is None:
        state.pop("first_output", None)
    path.write_text(existing + "\n```synora-lifecycle\n" + json.dumps(state) + "\n```\n", encoding="utf-8")


def release_receipt(project, key):
    return {"scope": "release", "receipt": key + ".txt",
            "sha256": file_hash(project, key + ".txt", "Synthetic fixture for release evidence"),
            "artifacts": {key + ".html": file_hash(project, key + ".html", "Reviewed fixture output")}}


class LifecycleTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory(prefix="synora-lifecycle-")
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name)
        self.baseline = {"objective": "Instrument run planner", "release": "first", "scope": "initial_release",
                         "approved_by": "researcher", "approval": "Start the approved first release.",
                         "requirements": [self.requirement("models"), self.requirement("catalog")],
                         "lifecycle": lifecycle_fixture(self.project, ["models"])}
        self.lifecycle = self.baseline["lifecycle"]
        self.resources = self.lifecycle["resources"]
        self.now = time()
        self.record_baseline()
        self.boundary = boundary_fixture(self.project, self.digest, ["models"], self.now)

    def requirement(self, name):
        return {"id": name, "criterion": "Display traceable records.", "reason": "Researchers inspect records.",
                "intent": "Preserve evidence.", "component": name, "requires": {"function": "release"},
                "researcher_visible": name == "models"}

    def record_baseline(self, *, update_boundary=False, reviewed=True):
        (self.project / "SYNORA.md").write_text("~~~\nProject\n~~~\n\n```synora-acceptance\n" +
            json.dumps(self.baseline) + "\n```\n", encoding="utf-8")
        self.digest = read_baseline(self.project)[1]
        reviewed_output = first_output_receipt(self.project, self.lifecycle["mock"], self.digest, reviewed=True) if reviewed else None
        record_work_state(self.project, self.digest, first_output=reviewed_output)
        if update_boundary:
            self.boundary["digest"] = self.digest

    def check(self):
        from check_lifecycle import read_work_state
        current = read_work_state(self.project)
        details = {key: self.boundary[key] for key in ("reservations", "intent_change", "pause") if key in self.boundary}
        if "pause" in details:
            details["pause"] = {key: value for key, value in details["pause"].items() if key != "runtime"}
        record_work_state(self.project, self.digest, first_output=current.get("first_output"), **details)
        return assess_work(self.project, self.baseline, self.digest, self.boundary, now=self.now)["state"]

    def agreement(self, ids):
        return {"goal_kind": "product", "outcome": "Deliver the approved product", "scope": ["Build first slice."],
                "limits": "Approved bounded tranche only.", "done_when": ["Verify first slice."],
                "product": {"objective": self.baseline["objective"], "component": "browser",
                            "output_effect": "Display sources next to records."},
                "acceptance_digest": self.digest, "requirement_ids": ids, "boundary": self.boundary}

    def test_provisional_agreement_and_revised_mock_cannot_start_product(self):
        mock = self.lifecycle["mock"]
        mock["approved_by"] = "pending"
        self.record_baseline(update_boundary=True)
        with self.assertRaisesRegex(ValueError, "approved mock"):
            prepare_goal(self.project, self.agreement(["models"]))
        mock["approved_by"] = "researcher"
        self.record_baseline(update_boundary=True)
        file_hash(self.project, "mock.md", "Researcher has not approved this interpretation.")
        with self.assertRaisesRegex(ValueError, "matching approved mock"):
            prepare_goal(self.project, self.agreement(["models"]))

    def test_critical_external_failure_blocks_dependent_work_only(self):
        self.lifecycle["dependencies"]["external"] = {
            "importance": "critical", "target": "model X revision 3", "environment": "approved host and account",
            "impact": "Model outputs define the analysis.", "requirement_ids": ["models"],
            "probe": {**release_receipt(self.project, "minimal-run"), "outcome": "failed"},
        }
        self.record_baseline(update_boundary=True)
        self.assertEqual(self.check(), "dependency_unverified")
        with self.assertRaisesRegex(ValueError, "dependency_unverified"):
            prepare_goal(self.project, self.agreement(["models"]))
        self.boundary.update(kind="reversible", reuse_if_dependency_fails="Independent interface fixture.")
        self.assertEqual(self.check(), "ready")
        self.boundary.update(kind="validation")
        self.assertEqual(self.check(), "ready")
        self.boundary.update(kind="implementation", requirements=["catalog"])
        self.assertEqual(self.check(), "ready")
        self.assertIn(self.digest, prepare_goal(self.project, self.agreement(["catalog"]))["native_request"]["objective"])

    def test_synthetic_probe_and_wrong_environment_are_insufficient(self):
        row = {"importance": "critical", "target": "model X", "environment": "account A",
               "impact": "Results depend on this processing.", "requirement_ids": ["models"]}
        self.lifecycle["dependencies"]["external"] = row
        row["probe"] = {**release_receipt(self.project, "probe"), "scope": "synthetic", "outcome": "passed",
                        "target": "model X", "environment": "account A",
                        "checks": dict.fromkeys(("exists", "accessible", "usable", "executed", "suitable"), True)}
        self.assertEqual(self.check(), "dependency_unverified")
        row["probe"].update(scope="release", environment="account B")
        self.assertEqual(self.check(), "dependency_unverified")
        row["probe"]["environment"] = "account A"
        self.assertEqual(self.check(), "ready")

    def test_eligible_work_skips_dependency_wait_after_a_milestone(self):
        self.lifecycle["dependencies"]["external"] = {
            "importance": "critical", "target": "model X", "environment": "approved host",
            "impact": "Controls one result.", "requirement_ids": ["models"],
        }
        self.record_baseline(update_boundary=True)
        progress = {key: {"next": {"status": "ready", "action": "Build " + key}} for key in ("catalog", "models")}
        gate = evaluate(self.project, {"objective": self.baseline["objective"]},
                        {"approved_digest": self.digest, "progress": progress})
        self.assertEqual(eligible_work(gate, progress)[0], "catalog")
        self.assertFalse(gate["ready"])

    def test_parallel_reservations_apply_once_to_the_same_account(self):
        self.assertEqual(self.check(), "ready")
        self.boundary["reservations"] = {"worker-1": {"account": "codex",
                                           "windows": {"batch": {"cycle": "batch-1", "amount": 3}}}}
        self.assertEqual(self.check(), "resource_limit")
        self.boundary["reservations"]["worker-1"]["windows"]["batch"]["cycle"] = "unknown-cycle"
        self.assertEqual(self.check(), "reservation_unverified")

    def provider_windows(self):
        self.resources["control"] = "assisted"
        self.resources["accounts"]["codex"]["windows"] = {
            "short": {"metric": "percent", "cap": 60, "reserve": 5},
            "long": {"metric": "percent", "cap": 90, "reserve": 5},
        }
        self.boundary["estimates"]["codex"] = {"short": 3, "long": 3}
        self.boundary["observations"]["codex"] = {
            window: {"source": "provider", "used": 30, "observed_at": self.now,
                     "cycle": "new-cycle", "resets_at": self.now + 3600}
            for window in ("short", "long")
        }

    def test_user_allowance_and_long_provider_window_are_both_enforced(self):
        self.provider_windows()
        self.assertEqual(self.check(), "ready")
        self.boundary["observations"]["codex"]["short"]["used"] = 54
        self.assertEqual(self.check(), "resource_limit")
        self.boundary["observations"]["codex"]["short"]["used"] = 10
        self.boundary["observations"]["codex"]["long"]["used"] = 100
        self.assertEqual(self.check(), "resource_limit")

    def test_usage_unavailable_uses_only_agreed_manual_allocation(self):
        self.assertEqual(self.check(), "ready")
        self.provider_windows()
        self.boundary["observations"]["codex"]["long"]["source"] = "token_estimate"
        self.assertEqual(self.check(), "provider_window_unverified")
        self.boundary["observations"]["codex"]["long"]["observed_at"] -= 121
        self.assertEqual(self.check(), "resource_observation_missing")

    def pause(self, reason="budget", mode="automatic"):
        checkpoint = {"path": "paused-checkpoint.md",
                      "sha256": file_hash(self.project, "paused-checkpoint.md", "Work awaiting the next batch.")}
        pause = {"id": "pause-17", "reason": reason, "workspace": str(self.project), "baseline": self.digest,
                 "checkpoint": checkpoint,
                 "goal": "goal-17", "cohort": "registered-roles", "tasks": "unfinished-tasks",
                 "expected": ["Architect", "Claude", "worker", "continuation"],
                 "limit_windows": {"codex": {"long": {"cycle": "old-cycle", "resets_at": self.now - 10}}},
                 "runtime": {"complete": True, "dispatch_fenced": True, "observed_at": self.now,
                             "actors": {"Architect": "paused", "Claude": "stopped", "worker": "drained",
                                        "continuation": "paused"}}}
        pause["resume"] = {key: pause[key] for key in ("workspace", "baseline", "checkpoint", "goal", "cohort", "tasks")}
        pause["resume"].update(pause_id=pause["id"], mode=mode, requested_by="researcher",
                               request="Resume the approved work.")
        self.boundary["pause"] = pause
        return pause

    def test_budget_pause_requires_all_workers_and_goal_to_drain(self):
        self.provider_windows()
        pause = self.pause()
        pause["runtime"]["actors"]["worker"] = "abandoned"
        self.assertEqual(self.check(), "pause_pending")
        pause["runtime"]["actors"]["worker"] = "drained"
        self.assertEqual(self.check(), "paused")

    def test_user_pause_cannot_auto_resume_on_reset(self):
        self.provider_windows()
        self.resources["auto_resume"] = True
        pause = self.pause(reason="user")
        self.assertEqual(self.check(), "paused")
        pause["resume"]["mode"] = "manual"
        self.assertEqual(self.check(), "resume_ready")
        pause["id"] = "pause-18"
        self.assertEqual(self.check(), "paused")

    def test_budget_auto_resume_needs_consent_reset_and_checkpoint_identity(self):
        self.provider_windows()
        pause = self.pause()
        self.assertEqual(self.check(), "paused")
        self.resources["auto_resume"] = True
        self.boundary["observations"]["codex"]["long"]["cycle"] = "old-cycle"
        self.assertEqual(self.check(), "await_verified_reset")
        self.boundary["observations"]["codex"]["long"]["cycle"] = "new-cycle"
        self.assertEqual(self.check(), "resume_ready")
        pause["resume"]["goal"] = "other"
        self.assertEqual(self.check(), "reconcile_resume_state")
        pause["resume"]["goal"] = pause["goal"]
        file_hash(self.project, "paused-checkpoint.md", "The preserved checkpoint changed.")
        self.assertEqual(self.check(), "reconcile_resume_state")

    def test_omitting_the_persisted_user_pause_cannot_activate_a_goal(self):
        self.pause(reason="user")
        self.assertEqual(self.check(), "paused")
        del self.boundary["pause"]
        result = assess_work(self.project, self.baseline, self.digest, self.boundary, now=self.now)
        self.assertEqual(result["state"], "pause_pending")
        with self.assertRaisesRegex(ValueError, "pause is still in force"):
            prepare_goal(self.project, self.agreement(["models"]))
        plan = {"phase": "Verification", "thread": "architect", "development_objective": "Verify setup",
                "next": {"status": "ready", "action": "Schedule setup"}, "runtime": {"activation": "unavailable"}}
        result = assess(plan, project=self.project)
        self.assertEqual(result["action"], "preserve_project_pause")
        setup_agreement = self.agreement(["models"])
        setup_agreement = {key: value for key, value in setup_agreement.items()
                           if key not in ("product", "acceptance_digest", "requirement_ids", "boundary")}
        setup_agreement["goal_kind"] = "setup"
        with self.assertRaisesRegex(ValueError, "pause is still in force"):
            prepare_goal(self.project, setup_agreement)

    def test_missing_worker_drains_keep_pause_pending(self):
        pause = self.pause(reason="user")
        del pause["runtime"]["actors"]["worker"]
        self.assertEqual(self.check(), "pause_pending")

    def test_active_native_goal_prevents_whole_project_pause_confirmation(self):
        pause = self.pause(reason="user", mode="manual")
        self.assertEqual(pause["runtime"]["actors"]["Architect"], "paused")
        self.assertEqual(self.check(), "resume_ready")
        plan = {"phase": "Product", "thread": "architect", "development_objective": "Continue product",
                "next": {"status": "ready", "action": "Verify output"}, "boundary": self.boundary,
                "runtime": {"activation": "native", "user_stop": True}}
        native = {"thread": "architect", "observed_at": self.now, "response": {"result": {"goal": {
            "threadId": "architect", "objective": "Continue product", "status": "active", "createdAt": 10,
        }}}}
        result = assess(plan, native, project=self.project)
        self.assertEqual(result["lifecycle_state"], "pause_pending")
        self.assertFalse(result["may_end"])

    def test_native_boundary_and_successor_milestone_keep_product_open(self):
        model_goal = prepare_goal(self.project, self.agreement(["models"]))["native_request"]["objective"]
        product = {"objective": self.baseline["objective"], "component": "Models",
                   "milestone": "Show the model record", "output_effect": "Inspect a traceable record"}
        receipt = {"thread": "architect", "observed_at": self.now, "response": {"result": {"goal": None}}}
        progress = {}
        plan = {"phase": "Development", "thread": "architect", "development_objective": model_goal,
                "product": product, "boundary": self.boundary, "runtime": {"activation": "native"},
                "acceptance": {"approved_digest": self.digest, "progress": progress},
                "next": {"status": "ready", "action": "Build models"}}
        self.assertEqual(assess(plan, receipt, project=self.project)["action"], "activate_development_goal")
        receipt["response"]["result"]["goal"] = {
            "threadId": "architect", "objective": model_goal, "status": "active", "createdAt": 10,
        }
        self.assertEqual(assess(plan, receipt, project=self.project)["action"], "work_this_turn")
        receipt["response"]["result"]["goal"]["status"] = "complete"
        progress["models"] = {"status": "verified", "evidence": {
            "function": release_receipt(self.project, "models-ui"),
            "mock_alignment": {**release_receipt(self.project, "reviewed-ui"), "outcome": "aligned",
                               "baseline": self.digest, "mock_sha256": self.lifecycle["mock"]["sha256"],
                               "reviewed_by": "researcher", "review": "Decision 4, final comparison"},
        }}
        self.boundary["requirements"] = ["catalog"]
        catalog_goal = prepare_goal(self.project, self.agreement(["catalog"]))["native_request"]["objective"]
        progress["catalog"] = {"next": {"status": "ready", "action": "Build catalog",
                                        "development_objective": catalog_goal}}
        plan["next"] = {"status": "none", "completion_evidence": "Models milestone verified."}
        result = assess(plan, receipt, project=self.project)
        self.assertEqual(result["action"], "activate_development_goal")
        self.assertEqual(result["native_request"]["objective"], catalog_goal)
        self.assertFalse(result["acceptance"]["ready"])

    def test_critical_wait_carries_to_downstream_requirements(self):
        self.lifecycle["dependencies"]["external"] = {
            "importance": "critical", "target": "model X", "environment": "approved host",
            "impact": "Controls model results.", "requirement_ids": ["models"],
        }
        self.baseline["requirements"][1]["depends_on"] = ["models"]
        self.record_baseline(update_boundary=True)
        self.boundary["requirements"] = ["catalog"]
        self.assertEqual(self.check(), "dependency_unverified")

    def test_material_intent_change_holds_only_affected_implementation(self):
        self.boundary["intent_change"] = {"baseline": self.digest, "requirements": ["models"],
                                          "difference": "The result would no longer distinguish estimates."}
        self.assertEqual(self.check(), "intent_approval_required")
        self.boundary["requirements"] = ["catalog"]
        self.assertEqual(self.check(), "ready")

    def test_acceptance_needs_delivered_output_compared_with_approved_mock(self):
        product = {"objective": self.baseline["objective"]}
        progress = {key: {"status": "verified", "evidence": {"function": release_receipt(self.project, key)}}
                    for key in ("models", "catalog")}
        acceptance = {"approved_digest": self.digest, "progress": progress}
        self.assertEqual(evaluate(self.project, product, acceptance)["pending"][0]["missing_checks"],
                         ["mock_alignment"])
        progress["models"]["evidence"]["mock_alignment"] = {
            **release_receipt(self.project, "comparison"), "outcome": "aligned", "baseline": self.digest,
            "mock_sha256": self.lifecycle["mock"]["sha256"],
        }
        # An AI comparison alone does not close a requirement the researcher will look at.
        self.assertFalse(evaluate(self.project, product, acceptance)["ready"])
        progress["models"]["evidence"]["mock_alignment"].update(
            reviewed_by="researcher", review="Decision 4, delivered screen beside the mock")
        self.assertTrue(evaluate(self.project, product, acceptance)["ready"])
        file_hash(self.project, "comparison.html", "Work changed after comparison.")
        self.assertFalse(evaluate(self.project, product, acceptance)["ready"])

    def admit(self, ids, **state):
        self.boundary["requirements"] = ids
        record_work_state(self.project, self.digest, **state)
        return assess_work(self.project, self.baseline, self.digest, self.boundary, now=self.now)["state"]

    def test_visible_by_default_with_internal_exception(self):
        self.baseline["requirements"][1].pop("researcher_visible")
        self.record_baseline(update_boundary=True)
        with self.assertRaisesRegex(ValueError, "catalog"):
            self.check()
        self.lifecycle["mock"]["requirement_ids"] = ["models", "catalog"]
        self.record_baseline(update_boundary=True)
        self.assertEqual(self.check(), "ready")
        self.baseline["requirements"][1]["researcher_visible"] = "false"
        self.record_baseline(update_boundary=True)
        with self.assertRaisesRegex(ValueError, "Use false only"):
            self.check()

    def test_text_fallback_needs_a_recorded_reason(self):
        mock = self.lifecycle["mock"]
        mock["form"] = "text"
        self.record_baseline(update_boundary=True)
        with self.assertRaisesRegex(ValueError, "text_reason"):
            self.check()
        mock["text_reason"] = "The product result is a plain-text instrument schedule."
        self.record_baseline(update_boundary=True)
        self.assertEqual(self.check(), "ready")

    def test_alignment_record_hash_is_checked(self):
        file_hash(self.project, "alignment.md", "Changed after the review.")
        with self.assertRaisesRegex(ValueError, "actual record"):
            self.check()

    def test_broader_implementation_waits_for_attributed_slice_review(self):
        mock = self.lifecycle["mock"]
        self.assertEqual(self.admit(["models"], first_output=None), "first_output_slice_required")
        with self.assertRaisesRegex(ValueError, "first_output_slice_required"):
            prepare_goal(self.project, self.agreement(["models"]))
        declared = {"baseline": self.digest, "requirement_ids": ["models", "catalog", "other"]}
        self.assertEqual(self.admit(["models"], first_output=declared), "ready")
        self.assertEqual(self.admit(["models", "catalog"], first_output=declared), "first_output_review_required")
        self.boundary["kind"] = "validation"
        self.assertEqual(self.admit(["catalog"], first_output=declared), "ready")
        self.boundary["kind"] = "implementation"
        shown = first_output_receipt(self.project, mock, self.digest, reviewed=False)
        self.assertEqual(self.admit(["models"], first_output=shown), "first_output_review_required")
        reviewed = first_output_receipt(self.project, mock, self.digest, reviewed=True)
        self.assertEqual(self.admit(["catalog"], first_output=reviewed), "ready")
        file_hash(self.project, "first-output.html", "Changed output.")
        self.assertEqual(self.admit(["catalog"], first_output=reviewed), "first_output_review_required")

    def test_stale_approval_with_identical_mock_bytes_requires_a_new_review(self):
        mock = self.lifecycle["mock"]
        reviewed = first_output_receipt(self.project, mock, self.digest, reviewed=True)
        self.assertEqual(self.admit(["catalog"], first_output=reviewed), "ready")
        self.baseline["approval"] = "Changed interpretation or user approval."
        self.record_baseline(update_boundary=True, reviewed=False)
        self.assertEqual(self.admit(["catalog"], first_output=reviewed), "first_output_slice_required")
        self.assertEqual(self.admit(["catalog"], first_output={**reviewed, "baseline": self.digest}),
                         "first_output_review_required")

    def test_first_slice_cannot_depend_on_another_visible_result(self):
        self.baseline["requirements"][1].update(researcher_visible=True)
        self.baseline["requirements"][0]["depends_on"] = ["catalog"]
        self.lifecycle["mock"]["requirement_ids"] = ["models", "catalog"]
        self.record_baseline(update_boundary=True)
        with self.assertRaisesRegex(ValueError, "researcher_visible: false"):
            self.check()

    def test_matrix_remains_first_output_with_internal_storage_prerequisite(self):
        storage = self.requirement("data-storage")
        matrix = self.requirement("matrix")
        for requirement in (storage, matrix):
            requirement.pop("researcher_visible")
        matrix["depends_on"] = ["data-storage"]
        self.baseline["requirements"] = [storage, matrix]
        self.lifecycle["mock"].update(
            first_output_requirement="matrix", requirement_ids=["matrix", "data-storage"],
        )
        self.record_baseline(update_boundary=True, reviewed=False)
        ids = ["data-storage", "matrix"]
        self.boundary["requirements"] = ids
        with self.assertRaisesRegex(ValueError, "First output 'matrix'.*data-storage.*researcher_visible: false"):
            prepare_goal(self.project, self.agreement(ids))

        storage["researcher_visible"] = False
        self.lifecycle["mock"]["requirement_ids"] = ["matrix"]
        self.record_baseline(update_boundary=True, reviewed=False)
        self.assertEqual(self.admit(ids, first_output={"baseline": self.digest}), "ready")
        prepared = prepare_goal(self.project, self.agreement(ids))
        self.assertIn("This milestone addresses:\n- data-storage\n- matrix", prepared["native_request"]["objective"])
        self.assertEqual(self.lifecycle["mock"]["first_output_requirement"], "matrix")

    def test_v019_adoption_preserves_evidence_and_allows_bounded_validation(self):
        mock = self.lifecycle["mock"]
        for field in ("alignment", "form", "first_output_requirement"):
            del mock[field]
        self.record_baseline(update_boundary=True, reviewed=False)
        with self.assertRaisesRegex(ValueError, "alignment_update_required"):
            prepare_goal(self.project, self.agreement(["models"]))
        self.boundary["kind"] = "validation"
        self.assertEqual(self.check(), "ready")
        gate = evaluate(self.project, {"objective": self.baseline["objective"]},
                        {"approved_digest": self.digest, "progress": {}})
        self.assertEqual(gate["first_output"], "alignment_update_required")
        self.assertEqual(read_baseline(self.project)[1], self.digest)

    def test_continuity_prioritizes_slice_review_and_allows_explicit_probes(self):
        mock = self.lifecycle["mock"]
        plan = {"phase": "Development", "thread": "Architect", "development_objective": "Build first output",
                "product": {"objective": self.baseline["objective"], "component": "Schedule",
                            "milestone": "Show the run", "output_effect": "Compare slots"},
                "boundary": self.boundary, "runtime": {"activation": "unavailable"},
                "acceptance": {"approved_digest": self.digest, "progress": {}},
                "next": {"status": "ready", "action": "Build the selected requirement."}}
        self.admit(["models"], first_output=None)
        self.assertEqual(assess(plan, project=self.project)["action"], "record_first_output_slice")
        self.admit(["models"], first_output={"baseline": self.digest})
        self.assertEqual(assess(plan, project=self.project)["action"], "work_this_turn")
        self.admit(["catalog"], first_output={"baseline": self.digest})
        self.assertEqual(assess(plan, project=self.project)["action"], "select_first_output_work")
        shown = first_output_receipt(self.project, mock, self.digest, reviewed=False)
        self.admit(["models"], first_output=shown)
        self.assertEqual(assess(plan, project=self.project)["action"], "review_first_output")
        self.boundary.update(kind="validation", requirements=["catalog"])
        self.assertEqual(assess(plan, project=self.project)["action"], "review_first_output")
        plan["acceptance"]["progress"]["catalog"] = {"next": {
            "status": "ready", "kind": "validation", "action": "Check the independent input format."}}
        result = assess(plan, project=self.project)
        self.assertEqual(result["action"], "work_this_turn")
        self.assertEqual(result["next_requirement"], "catalog")
        self.assertTrue(result["first_output_review_pending"])
        self.boundary["estimates"]["codex"]["batch"] = 10
        limited = assess(plan, project=self.project)
        self.assertEqual(limited["lifecycle"]["state"], "resource_limit")
        self.assertTrue(limited["first_output_review_pending"])
        self.boundary["estimates"]["codex"]["batch"] = 2
        plan["runtime"].update(user_stop=True, resume="Wait for the researcher.")
        self.assertEqual(assess(plan, project=self.project)["action"], "honor_user_stop")
        plan["runtime"].pop("user_stop")
        del plan["acceptance"]["progress"]["catalog"]
        plan["next"] = {"status": "ready", "kind": "validation", "action": "Inspect a bounded feasibility probe."}
        self.assertEqual(assess(plan, project=self.project)["action"], "work_this_turn")
        reviewed = first_output_receipt(self.project, mock, self.digest, reviewed=True)
        self.boundary["kind"] = "implementation"
        self.admit(["catalog"], first_output=reviewed)
        plan["next"] = {"status": "ready", "action": "Build catalog."}
        self.assertEqual(assess(plan, project=self.project)["action"], "work_this_turn")

    def test_unknown_charge_and_purchases_require_separate_approval(self):
        self.boundary["estimates"]["paid-api"] = {"credits": 1}
        self.assertEqual(self.check(), "resource_scope_unapproved")
        del self.boundary["estimates"]["paid-api"]
        self.boundary["operation"] = "purchase"
        self.assertEqual(self.check(), "funding_change_requires_approval")
        self.boundary["operation"] = "run"
        account = self.resources["accounts"]["codex"]
        account["funding"] = "paid"
        account["currency"] = "USD"
        account["purpose"] = "A bounded test"
        account["windows"]["cash"] = {"metric": "spend", "cap": 1, "reserve": 0.1}
        with self.assertRaisesRegex(ValueError, "separate paid approval"):
            self.check()


if __name__ == "__main__":
    unittest.main()
