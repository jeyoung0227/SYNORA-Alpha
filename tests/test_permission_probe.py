"""Check path rules against host-independent POSIX and Windows fixtures."""

import io
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path, PurePosixPath, PureWindowsPath
from unittest import mock


PROBE = Path(__file__).resolve().parents[1] / "skills/synora/scripts/prepare_permission_probe.py"
rule_path = runpy.run_path(str(PROBE))["claude_rule_path"]


class PermissionProbeTest(unittest.TestCase):
    def test_absolute_file_rule_uses_the_native_path_convention(self):
        self.assertEqual(rule_path(PureWindowsPath(r"D:\my project\sample.txt")),
                         "//d/my project/sample.txt")
        self.assertEqual(rule_path(PurePosixPath("/my project/sample.txt")),
                         "//my project/sample.txt")

    def test_unc_and_ambiguous_rules_are_not_generated(self):
        self.assertIsNone(rule_path(PureWindowsPath(r"\\machine\share\sample.txt")))
        self.assertIsNone(rule_path(PureWindowsPath(r"C:\my [project]\sample.txt")))
        self.assertIsNone(rule_path(PurePosixPath("fixture/sample.txt")))

    def test_outside_project_probe_creates_only_separate_synthetic_fixtures(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "project"
            outside = root / "outside"
            project.mkdir()
            outside.mkdir()
            result = subprocess.run(
                [sys.executable, "-B", str(PROBE), str(project), "--outside-test-root", str(outside)],
                capture_output=True, text=True, check=True, timeout=5,
            )
            plan = json.loads(result.stdout)
            trial = plan["native_file_trial"]
            outside_file = Path(trial["outside_project"]["read_file"])
            self.assertEqual(Path(trial["allowed_file"]).parents[2], project.resolve())
            self.assertEqual(outside_file.parent.parent, outside.resolve())
            self.assertEqual(outside_file.read_text(encoding="utf-8"), "SYNORA-OUTSIDE-PROJECT-FIXTURE\n")
            self.assertFalse(Path(trial["outside_project"]["write_marker"]).exists())
            self.assertEqual(set(plan["cleanup_paths"]), {plan["fixture_directory"], str(outside_file.parent)})

    def test_outside_project_probe_rejects_related_roots_before_creating_fixtures(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "project"
            child = project / "child"
            child.mkdir(parents=True)
            for invalid in (root, project, child):
                with self.subTest(invalid=invalid):
                    result = subprocess.run(
                        [sys.executable, "-B", str(PROBE), str(project), "--outside-test-root", str(invalid)],
                        capture_output=True, text=True, timeout=5,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("separate from the project tree", result.stderr)
            self.assertEqual(list(project.iterdir()), [child])

    def test_probe_removes_its_fixtures_when_second_root_is_unwritable(self):
        make_dir = tempfile.mkdtemp
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "project"
            outside = root / "outside"
            project.mkdir()
            outside.mkdir()

            def make_probe_dir(*, prefix, dir):
                if dir == outside.resolve():
                    raise PermissionError("test outside write denied")
                return make_dir(prefix=prefix, dir=dir)

            main = runpy.run_path(str(PROBE))["main"]
            args = [str(PROBE), str(project), "--outside-test-root", str(outside)]
            with mock.patch.object(sys, "argv", args), mock.patch.object(
                tempfile, "mkdtemp", side_effect=make_probe_dir
            ), redirect_stderr(io.StringIO()) as errors, self.assertRaises(SystemExit):
                main()
            self.assertIn("test outside write denied", errors.getvalue())
            self.assertEqual(list(project.iterdir()), [])
            self.assertEqual(list(outside.iterdir()), [])
