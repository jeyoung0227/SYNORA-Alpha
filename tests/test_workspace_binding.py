"""Exercise the workspace guard at the initializer and Goal entry points."""

import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "synora" / "scripts"
with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
    import workspace_binding


class WorkspaceBindingTest(unittest.TestCase):
    def setUp(self):
        pilot = tempfile.TemporaryDirectory(prefix="synora-binding-", dir=ROOT)
        self.addCleanup(pilot.cleanup)
        self.project = Path(pilot.name).resolve()
        self.env = {"ORCA_STRUCTURED_SESSION": "1", "ORCA_AGENT_SESSION_ID": "architect"}
        self.workspace = {"path": str(self.project), "id": "checkout-id", "repoId": "project-id",
                          "hostId": "local", "instanceId": "checkout-instance"}
        self.place = {"worktreeId": "checkout-id", "hostId": "local", "agent": "codex",
                      "kind": "chat", "paneKey": "codex-tab:codex-leaf"}
        self.peer = {**self.place, "agent": "claude", "paneKey": "claude-tab:claude-leaf"}
        self.terminals = [{"handle": "term_architect", "agentIdentity": "codex",
                           "worktreeId": "checkout-id", "connected": True,
                           "tabId": "codex-tab", "leafId": "codex-leaf",
                           "incarnationId": "codex-process"}]

    def lookup(self, binary, *arguments):
        if arguments[:2] == ("worktree", "show"):
            return "runtime-id", {"worktree": self.workspace}
        if arguments[:2] == ("agent", "show"):
            session = arguments[2].split(":")[1]
            place = self.place if session == "architect" else self.peer
            places = [place] if place else []
            return "runtime-id", {"orcaSessionId": session, "places": places}
        if arguments[:2] == ("terminal", "list"):
            return "runtime-id", {"terminals": self.terminals}
        raise AssertionError(arguments)

    def invoke(self, script, *arguments, stdin=""):
        entry = runpy.run_path(str(SCRIPTS / script))["main"]
        output, errors = io.StringIO(), io.StringIO()
        with (patch.object(sys, "argv", [script, str(self.project), *arguments]),
              patch.object(sys, "path", [str(SCRIPTS), *sys.path]),
              patch.object(sys, "stdin", io.StringIO(stdin)),
              patch.dict(os.environ, self.env, clear=True),
              patch.object(Path, "cwd", return_value=self.project),
              patch.object(workspace_binding.shutil, "which", return_value="orca"),
              patch.object(workspace_binding, "read_orca", side_effect=self.lookup),
              contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors)):
            try:
                status = entry() or 0
            except SystemExit as error:
                status = error.code
        return status, json.loads(output.getvalue() or "{}"), errors.getvalue()

    def init(self, *extra):
        return self.invoke("initialize_project.py", "--checkpoint-only", "--apply",
                           "--orca-session", "architect", "--orca-peer", "scientist", *extra)

    def test_wrong_workspace_is_refused_before_any_write(self):
        self.peer["worktreeId"] = "other-worktree"
        status, result, _ = self.init()
        self.assertEqual(status, 1)
        self.assertIn("intended workspace", result["errors"][0])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_role_replacement_keeps_bound_checkpoint_and_binding(self):
        status, result, _ = self.init()
        self.assertEqual(status, 0)
        self.assertCountEqual(result["created"], [workspace_binding.BINDING_FILE, "SYNORA.md"])
        checkpoint = self.project / "SYNORA.md"
        original = checkpoint.read_bytes()
        self.place["paneKey"] = "reopened-tab:reopened-leaf"
        status, result, _ = self.init()
        self.assertEqual(status, 0)
        self.assertEqual(result["created"], [])
        self.assertEqual(checkpoint.read_bytes(), original)
        self.workspace["instanceId"] = "new-registration"
        status, result, _ = self.init()
        self.assertEqual(status, 1)
        self.assertEqual(result["files"][workspace_binding.BINDING_FILE], "review")

    def test_orca_invocation_without_role_cannot_create_checkpoint(self):
        status, result, _ = self.invoke("initialize_project.py", "--apply")
        self.assertEqual(status, 1)
        self.assertEqual(result["created"], [])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_goal_requires_saved_binding_and_codex_role(self):
        agreement = json.dumps({"outcome": "Verify a disposable fixture.",
                                "scope": ["Local synthetic checks"], "done_when": ["Review verified"],
                                "limits": "No outside work"})
        args = ["--agreement", "-", "--orca-session"]
        status, _, errors = self.invoke("prepare_goal.py", *args, "architect", stdin=agreement)
        self.assertEqual(status, 1)
        self.assertIn("Initialize or reconcile", errors)
        self.assertEqual(self.init()[0], 0)
        status, _, errors = self.invoke("prepare_goal.py", *args, "scientist", stdin=agreement)
        self.assertEqual(status, 1)
        self.assertIn("Codex Architect", errors)
        status, plan, _ = self.invoke("prepare_goal.py", *args, "architect", stdin=agreement)
        self.assertEqual(status, 0)
        self.assertEqual(plan["architect_session"], "architect")
        self.assertEqual(plan["workspace_binding"]["workspace"], "checkout-id")

    def test_other_workspace_refused_even_when_actor_matches(self):
        self.env["ORCA_WORKTREE_ID"] = "coordinator-workspace"
        status, result, _ = self.init()
        self.assertEqual(status, 1)
        self.assertIn("different workspace", result["errors"][0])

    def test_native_role_requires_matching_acting_identity(self):
        for environment in ({}, {"ORCA_STRUCTURED_SESSION": "1", "ORCA_AGENT_SESSION_ID": "scientist"},
                            {"ORCA_AGENT_SESSION_ID": "architect"}):
            with self.subTest(environment=environment):
                self.env = environment
                status, result, _ = self.init()
                self.assertEqual(status, 1)
                self.assertIn("acting Orca Chat", result["errors"][0])
                self.assertEqual(list(self.project.iterdir()), [])

    def test_closed_native_role_does_not_bind(self):
        self.place = None
        status, result, _ = self.init()
        self.assertEqual(status, 1)
        self.assertEqual(result["created"], [])

    def test_raw_terminal_needs_its_own_live_pane_and_cannot_prepare_goal(self):
        args = ["--orca-session", "term_architect"]
        self.env = {"ORCA_WORKTREE_ID": "checkout-id", "ORCA_TERMINAL_HANDLE": "term_unrelated"}
        status, result, _ = self.invoke("initialize_project.py", "--apply", *args)
        self.assertEqual(status, 1)
        self.assertEqual(result["created"], [])
        self.env["ORCA_TERMINAL_HANDLE"] = "term_architect"
        status, result, _ = self.invoke("initialize_project.py", "--apply", *args)
        self.assertEqual(status, 0)
        self.assertEqual(result["acting_role"]["identity_kind"], "terminal_handle")
        status, _, errors = self.invoke("prepare_goal.py", "--agreement", "-", *args)
        self.assertEqual(status, 1)
        self.assertIn("persisted Orca session ID", errors)
