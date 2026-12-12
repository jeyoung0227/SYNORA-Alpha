"""Check path rules against host-independent POSIX and Windows fixtures."""

import runpy
import unittest
from pathlib import Path, PurePosixPath, PureWindowsPath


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
