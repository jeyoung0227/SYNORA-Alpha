"""Check the formatting diagnostic on the reported link regression."""

from pathlib import Path
import subprocess
import sys
import unittest


CHECK = Path(__file__).resolve().parents[1] / "skills" / "synora" / "scripts" / "check_user_reply.py"


class CheckUserReplyTest(unittest.TestCase):
    def run_check(self, draft, *flags):
        return subprocess.run([sys.executable, "-B", str(CHECK), "-", *flags],
                              input=draft, text=True, capture_output=True, timeout=5)

    def test_default_flags_document_links_and_keeps_plain_provenance(self):
        draft = "The viewer shows the measured value and its source. Study (2025), DOI 10.1000/example."
        self.assertEqual(self.run_check(draft).returncode, 0)
        result = self.run_check(draft + "\nRead [the decision](SYNORA.md) first.")
        self.assertEqual(result.returncode, 2)
        self.assertIn("lines 2", result.stderr)

    def test_exception_requires_explanation_and_a_separate_trailing_line(self):
        link = "[Download sample](https://example.invalid/pilot.zip)"
        self.assertEqual(self.run_check("The archive contains one synthetic result.\n\n" + link,
                                        "--allow-trailing-links").returncode, 0)
        self.assertEqual(self.run_check("Open " + link, "--allow-trailing-links").returncode, 2)
        self.assertEqual(self.run_check(link, "--allow-trailing-links").returncode, 1)

    def test_catches_raw_reference_style_and_html_links(self):
        for draft in ("Details at https://example.invalid",
                      "Source at doi.org/10.1000/example",
                      "Details [here][design].\n[design]: technical.md",
                      'See <a href="technical.md">the design</a>.'):
            with self.subTest(draft=draft):
                self.assertEqual(self.run_check(draft).returncode, 2)

    def test_orca_visual_keeps_its_takeaway_in_the_reply(self):
        marker = '::orca-visual{file="pair-matrix.html" title="Synthetic observations"}'
        takeaway = "Five records are visible. Three have both measurements and support paired analysis."
        self.assertEqual(self.run_check(marker).returncode, 1)
        self.assertEqual(self.run_check(takeaway + "\n\n" + marker).returncode, 0)
