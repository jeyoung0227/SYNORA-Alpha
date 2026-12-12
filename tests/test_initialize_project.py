"""Offline checks for the local part of the SYNORA user journey."""

import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/synora/scripts"
INITIALIZER = SCRIPTS / "initialize_project.py"
INVENTORY = SCRIPTS / "inspect_environment.py"


class InitializeProjectTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="synora-journey-", dir=ROOT)
        self.addCleanup(self.directory.cleanup)
        self.workspace = Path(self.directory.name)
        self.project = self.workspace / "project with spaces"
        self.project.mkdir()
        self.handoff = self.workspace / "handoff.md"
        self.handoff.write_text(
            "<!-- SYNORA handoff v1 -->\n# Project\n\nRecord a small garden's growth.\n",
            encoding="utf-8",
        )

    def run_initializer(self, *arguments, status=0, handoff_input=None):
        result = subprocess.run(
            [sys.executable, str(INITIALIZER), str(self.project), "--standalone", *map(str, arguments)],
            capture_output=True,
            input=handoff_input,
            text=True,
            encoding="utf-8",
            timeout=5,
        )
        self.assertEqual(result.returncode, status, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def run_planner(self, script, agreement, *arguments):
        route = ["--standalone"] if script == "prepare_goal.py" else []
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / script), *arguments, *route, "--agreement", "-"],
            input=json.dumps(agreement),
            capture_output=True,
            text=True,
            timeout=5,
            cwd=self.project,
            check=True,
        )
        return json.loads(result.stdout)

    def test_new_project_journey_preserves_decision_and_development_through_mode_changes(self):
        purpose = "Describe temperature differences for the observed complete sensor pairs."
        handoff = (
            "<!-- SYNORA handoff v1 -->\n# Sensor comparison\n\n"
            f"{purpose}\n"
            "Delegate a descriptive summary. Reserve extrapolation beyond the observed sensors.\n"
        )
        self.run_initializer("--handoff-file", "-", "--apply", handoff_input=handoff)
        checkpoint = self.project / "SYNORA.md"
        record = checkpoint.read_text(encoding="utf-8")
        self.assertIn(purpose, record)
        self.assertIn("Reserve extrapolation beyond the observed sensors.", record)
        self.assertIn("Mode 2 is the default", record)

        goal_agreement = {
            "outcome": purpose,
            "scope": ["Compare complete pairs without changing interpretation limits."],
            "done_when": ["An independent reviewer checks the rendered comparison."],
            "limits": "Disposable fixture and no external actions.",
        }
        goal_initial = self.run_planner("prepare_goal.py", goal_agreement, str(self.project))
        self.assertEqual(goal_initial["mode"], 2)
        self.assertIn(str(self.project), goal_initial["native_request"]["objective"])
        self.assertIn(purpose, goal_initial["native_request"]["objective"])
        observer_agreement = {"repository": "example-lab/sensor-comparison"}
        self.assertEqual(self.run_planner("prepare_observer.py", observer_agreement)["action"],
                         "not_requested")

        for mode, action in [(1, "not_requested"), (3, "check_existing")]:
            with self.subTest(mode=mode):
                goal = self.run_planner("prepare_goal.py", {**goal_agreement, "mode": mode},
                                        str(self.project))
                observer = self.run_planner("prepare_observer.py", {**observer_agreement, "mode": mode})
                self.assertEqual(goal["native_request"], goal_initial["native_request"])
                self.assertEqual(observer["action"], action)
        resumed = self.run_initializer("--apply")
        self.assertEqual(resumed["created"], [])
        self.assertEqual(checkpoint.read_text(encoding="utf-8"), record)

    @unittest.skipUnless(shutil.which("git"), "Git is not installed")
    def test_adoption_journey_keeps_existing_checkout_and_scopes_observer_preflight(self):
        subprocess.run(
            ["git", "init", "--template=", "--initial-branch=reports/current", str(self.project)],
            check=True, capture_output=True, timeout=5,
        )
        instructions = self.project / "AGENTS.md"
        decision = self.project / "DECISIONS.md"
        work = self.project / "draft.py"
        existing = {
            instructions: b"Keep the existing workflow and provisional results.\n",
            decision: b"D-17 reserves new eligibility rules for the scientist.\n",
            work: b"# Unfinished implementation.\n",
        }
        for path, contents in existing.items():
            path.write_bytes(contents)
        self.assertEqual(
            self.run_initializer("--checkpoint-only", "--apply")["created"],
            ["SYNORA.md"],
        )
        scan = subprocess.run(
            [sys.executable, str(INVENTORY), str(self.project)],
            cwd=self.project, check=True, capture_output=True, text=True, timeout=5,
        )
        branch = json.loads(scan.stdout)["git"]["branch"]
        self.assertEqual(branch, "reports/current")
        reporting = {
            "repository": "example-lab/existing-sensor-study",
            "branch": branch,
            "mode": 3,
            "record_paths": ["DECISIONS.md"],
            "existing_task": "none_found",
        }
        preflight = self.run_planner("prepare_observer.py", reporting)
        self.assertIn("`reports/current`", preflight["run_prompt"])
        self.assertIn("`DECISIONS.md`", preflight["run_prompt"])
        self.assertFalse(preflight["schedule_confirmed"])
        reused = self.run_planner("prepare_observer.py", {**reporting, "existing_task": "healthy"})
        self.assertEqual(reused["action"], "reuse")
        self.assertNotIn("chat_request", reused)
        self.assertEqual({path: path.read_bytes() for path in existing}, existing)
        expected_names = {path.name for path in existing} | {".git", "SYNORA.md"}
        self.assertEqual({path.name for path in self.project.iterdir()}, expected_names)

    def test_handoff_pasted_once_can_be_imported_without_a_transfer_file(self):
        handoff = self.handoff.read_text(encoding="utf-8")
        self.handoff.unlink()
        fenced = "\ufeff```markdown\n" + handoff + "\n정원 기록\n```\n"
        self.run_initializer("--handoff-file", "-", "--apply", handoff_input=fenced)
        checkpoint = self.project / "SYNORA.md"
        saved = checkpoint.read_text(encoding="utf-8")
        self.assertEqual(saved.count("Record a small garden's growth."), 1)
        self.assertIn("정원 기록", saved)
        self.assertEqual(self.run_initializer("--apply")["created"], [])
        self.assertEqual(checkpoint.read_text(encoding="utf-8"), saved)

    @unittest.skipUnless(shutil.which("git"), "Git is not installed")
    def test_inventory_uses_actual_branch_and_ignores_other_repository(self):
        project = self.project.resolve()
        subprocess.run(
            ["git", "init", "--template=", "--initial-branch=master", str(project)],
            check=True,
            capture_output=True,
            timeout=5,
        )
        sibling = self.workspace / "unrelated"
        sibling.mkdir()
        subprocess.run(
            ["git", "init", "--template=", "--initial-branch=other", str(sibling)],
            check=True,
            capture_output=True,
            timeout=5,
        )
        env = dict(os.environ, GIT_DIR=str(sibling / ".git"), GIT_WORK_TREE=str(sibling))

        def scan(target, working_directory):
            result = subprocess.run(
                [sys.executable, str(INVENTORY), str(target)],
                capture_output=True,
                text=True,
                cwd=working_directory,
                env=env,
                timeout=5,
                check=True,
            )
            return json.loads(result.stdout)

        actual = scan(project, sibling)
        self.assertEqual(actual["git"], {"state": "branch", "root": str(project), "branch": "master"})
        self.assertFalse(actual["working_directory_in_project"])
        nested = project / "independent folder"
        nested.mkdir()
        scoped = scan(nested, nested)
        self.assertTrue(scoped["working_directory_in_project"])
        self.assertEqual(scoped["git"]["state"], "no_checkout_at_target")
        self.assertIsNone(scoped["git"]["root"])

        subprocess.run(
            ["git", "-C", str(project), "-c", "user.name=Synthetic Tester",
             "-c", "user.email=tester@example.invalid", "commit",
             "--no-gpg-sign", "--allow-empty", "-m", "Initial commit"],
            check=True,
            capture_output=True,
            timeout=5,
        )
        worktree = (self.workspace / "working checkout").resolve()
        subprocess.run(
            ["git", "-C", str(project), "worktree", "add", "-b", "tester/generated",
             str(worktree)],
            check=True,
            capture_output=True,
            timeout=5,
        )
        self.assertEqual(
            scan(worktree, worktree)["git"],
            {"state": "branch", "root": str(worktree), "branch": "tester/generated"},
        )

    def test_handoff_enters_local_checkpoint_and_resume_keeps_it(self):
        preview = self.run_initializer("--handoff-file", self.handoff)
        self.assertEqual(set(preview["files"].values()), {"create"})
        self.assertEqual(list(self.project.iterdir()), [])

        applied = self.run_initializer("--handoff-file", self.handoff, "--apply")
        self.assertCountEqual(applied["created"], ["AGENTS.md", "CLAUDE.md", "SYNORA.md"])
        checkpoint = self.project / "SYNORA.md"
        content = checkpoint.read_text(encoding="utf-8")
        self.assertIn("Record a small garden's growth.", content)
        self.assertIn("collaboration checks are pending", content)
        with checkpoint.open("a", encoding="utf-8") as record:
            record.write("\nPreserve this later decision.\n")
        updated = checkpoint.read_text(encoding="utf-8")

        (self.project / "CLAUDE.md").unlink()
        resumed = self.run_initializer("--apply")
        self.assertEqual(resumed["created"], ["CLAUDE.md"])
        self.assertEqual(checkpoint.read_text(encoding="utf-8"), updated)
        self.assertEqual(self.run_initializer("--apply")["created"], [])

    def test_existing_agent_instructions_are_adopted_without_changes(self):
        for name in ("AGENTS.md", "CLAUDE.md"):
            (self.project / name).write_text(name, encoding="utf-8")

        self.run_initializer("--apply", status=1)
        adopted = self.run_initializer("--adopt-existing", "--apply")
        self.assertEqual(adopted["created"], ["SYNORA.md"])
        self.assertEqual(adopted["instruction_binding"], "verify_existing_sessions_read_synora_checkpoint")
        for name in ("AGENTS.md", "CLAUDE.md"):
            self.assertEqual(adopted["files"][name], "keep_existing")
            self.assertEqual((self.project / name).read_text(encoding="utf-8"), name)

    def test_checkpoint_only_adopts_existing_project_without_changing_its_files(self):
        existing = {
            "AGENTS.md": b"Use the existing tests and local settings.\n",
            "draft.py": b"# In-progress work to keep.\n",
            "DECISIONS.md": b"Keep the reasoning and interpretation limits.\n",
        }
        for name, contents in existing.items():
            (self.project / name).write_bytes(contents)

        preview = self.run_initializer("--checkpoint-only", "--handoff-file", self.handoff)
        self.assertEqual(preview["files"], {"SYNORA.md": "create"})
        self.assertEqual({path.name for path in self.project.iterdir()}, existing.keys())

        applied = self.run_initializer("--checkpoint-only", "--handoff-file", self.handoff, "--apply")
        self.assertEqual(applied["created"], ["SYNORA.md"])
        self.assertIn("instruction_binding", applied)
        checkpoint = self.project / "SYNORA.md"
        saved = checkpoint.read_text(encoding="utf-8")
        for heading in ("Research intent and delegation", "Decisions and review evidence"):
            self.assertIn(heading, saved)
        self.assertIn("Record a small garden's growth.", saved)
        self.assertEqual(self.run_initializer("--checkpoint-only", "--apply")["created"], [])
        self.assertEqual(checkpoint.read_text(encoding="utf-8"), saved)
        self.assertFalse((self.project / "CLAUDE.md").exists())
        for name, contents in existing.items():
            self.assertEqual((self.project / name).read_bytes(), contents)

    def test_previous_generated_instructions_are_preserved_on_resume(self):
        initializer = runpy.run_path(str(INITIALIZER))
        instructions = self.project / "AGENTS.md"
        for version in ("LEGACY_PROJECT_INSTRUCTIONS", "METHOD_PROJECT_INSTRUCTIONS",
                        "GUIDED_PROJECT_INSTRUCTIONS", "CONTINUITY_PROJECT_INSTRUCTIONS",
                        "OUTPUT_PROJECT_INSTRUCTIONS"):
            with self.subTest(version=version):
                previous = initializer[version].encode("utf-8")
                instructions.write_bytes(previous)
                plan = self.run_initializer("--apply")
                self.assertEqual(plan["files"]["AGENTS.md"], "keep_existing")
                self.assertIn("instruction_binding", plan)
                self.assertEqual(instructions.read_bytes(), previous)

    def test_guided_checkpoint_keeps_runtime_unknowns_and_preserves_resume_state(self):
        self.run_initializer("--apply")
        checkpoint = self.project / "SYNORA.md"
        initial = checkpoint.read_text(encoding="utf-8")
        self.assertIn("| Development setup | Pending verification |", initial)
        self.assertIn("**Setup or verification Goal**", initial)
        self.assertIn("**Development Goal** — activation not verified", initial)
        self.assertIn("## Open issues and next action", initial)

        resumed = initial.replace(
            "| Development setup | Pending verification | Verify the required protected execution and collaboration for the work. Local files alone establish only the local setup step. |",
            "| Review pilot output | Decision needed | Researcher chooses how to label uncertain matches. |",
        ).replace("record any bounded setup test, its actual state and result.",
                  "review exchange test completed; recording verified.")
        checkpoint.write_text(resumed, encoding="utf-8")
        report = self.run_initializer("--apply")
        self.assertEqual(report["files"]["SYNORA.md"], "keep")
        self.assertEqual(report["created"], [])
        self.assertEqual(checkpoint.read_text(encoding="utf-8"), resumed)

    def test_checkpoint_only_preserves_an_unrelated_file_with_the_checkpoint_name(self):
        checkpoint = self.project / "SYNORA.md"
        existing = b"# Existing project document\n"
        checkpoint.write_bytes(existing)

        result = self.run_initializer("--checkpoint-only", "--apply", status=1)
        self.assertEqual(result["files"], {"SYNORA.md": "review"})
        self.assertEqual(result["created"], [])
        self.assertEqual(checkpoint.read_bytes(), existing)
        self.assertEqual(list(self.project.iterdir()), [checkpoint])

    def test_malformed_handoff_leaves_files_untouched(self):
        self.handoff.write_text("An unmarked brief.", encoding="utf-8")
        self.run_initializer("--handoff-file", self.handoff, "--apply", status=1)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_link_conflict_leaves_files_untouched(self):
        original = "Existing file outside the target project."
        self.handoff.write_text(original, encoding="utf-8")
        link = self.project / "AGENTS.md"
        try:
            link.symlink_to(self.handoff)
        except OSError as error:
            self.skipTest(f"Host did not permit creating a test symlink: {error}")
        result = self.run_initializer("--adopt-existing", "--apply", status=1)
        self.assertEqual(result["files"]["AGENTS.md"], "review")
        self.assertTrue(link.is_symlink())
        self.assertEqual(self.handoff.read_text(encoding="utf-8"), original)

    def test_pasted_handoff_and_later_handoff_review(self):
        original = self.handoff.read_text(encoding="utf-8")
        self.handoff.write_text("```markdown\n" + original + "```\n", encoding="utf-8-sig")
        self.run_initializer("--handoff-file", self.handoff, "--apply")
        checkpoint = self.project / "SYNORA.md"
        saved = checkpoint.read_text(encoding="utf-8")
        self.assertIn("Record a small garden's growth.", saved)

        self.handoff.write_text("<!-- SYNORA handoff v1 -->\n# Project\n\nA later decision.\n", encoding="utf-8")
        self.assertEqual(
            self.run_initializer("--handoff-file", self.handoff)["handoff"],
            "review_with_existing_checkpoint",
        )
        self.run_initializer("--handoff-file", self.handoff, "--apply", status=1)
        self.assertEqual(checkpoint.read_text(encoding="utf-8"), saved)

    def test_recognizable_token_is_refused_before_writing(self):
        token = "ghp_" + "SYNORAFIXTUREONLY"
        self.handoff.write_text(f"<!-- SYNORA handoff v1 -->\nToken: {token}\n", encoding="utf-8")
        result = self.run_initializer("--handoff-file", self.handoff, "--apply", status=1)
        self.assertIn("Remove token", result["errors"][0])
        self.assertNotIn(token, json.dumps(result))
        self.assertEqual(list(self.project.iterdir()), [])

    def test_crlf_checkout_is_reused_without_rewriting_existing_files(self):
        self.run_initializer("--apply")
        paths = [self.project / name for name in ("AGENTS.md", "CLAUDE.md", "SYNORA.md")]
        originals = {path: path.read_bytes().replace(b"\n", b"\r\n") for path in paths}
        for path, data in originals.items():
            path.write_bytes(data)
        self.assertEqual(self.run_initializer("--apply")["created"], [])
        self.assertEqual({path: path.read_bytes() for path in paths}, originals)

    def test_file_check_works_without_optional_unix_flags(self):
        initialize = runpy.run_path(str(INITIALIZER))
        target = self.project / "AGENTS.md"
        target.write_bytes(b"instructions\n")
        with patch.object(os, "O_NOFOLLOW", 0, create=True), patch.object(os, "O_NONBLOCK", 0, create=True):
            self.assertEqual(initialize["file_state"](target, b"instructions\n"), "keep")
            self.assertEqual(initialize["file_state"](target, b"different\n"), "review")

    def test_create_keeps_existing_file_on_collision(self):
        target = self.project / "AGENTS.md"
        target.write_bytes(b"original\n")
        with self.assertRaises(FileExistsError):
            runpy.run_path(str(INITIALIZER))["create_file"](target, b"replacement\n")
        self.assertEqual(target.read_bytes(), b"original\n")
        self.assertEqual(list(self.project.iterdir()), [target])
