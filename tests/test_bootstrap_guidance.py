"""Check the conversation-first contract in packaged onboarding instructions."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read_document(path):
    return (ROOT / path).read_text(encoding="utf-8")


class BootstrapGuidanceTests(unittest.TestCase):
    def test_start_skill_and_release_notes_identify_the_same_version(self):
        start = read_document("START.md")
        skill = read_document("skills/synora/SKILL.md")
        release = read_document("RELEASE_NOTES.md")
        version = re.search(r"\*\*(v\d+\.\d+\.\d+-alpha)\b", start).group(1)
        self.assertIn(f"  version: {version[1:]}", skill)
        self.assertTrue(release.startswith(f"# {version}"))
        self.assertIn("Keep the selected version", start)
        self.assertIn("default branch", read_document("README.md"))

    def test_entry_points_keep_research_comparisons_in_chat(self):
        for path in ("START.md", "skills/synora/SKILL.md"):
            with self.subTest(document=path):
                document = read_document(path)
                self.assertIn("in the reply", document)
                self.assertRegex(document, r"(?:Never|Do not)[^.]*HTML files")
                self.assertIn("visible without a click or link", document)
                self.assertIn("scratch", document)

    def test_standalone_guide_has_complete_workspace_and_chat_steps(self):
        start = read_document("START.md")
        fields, launch = start.split("### Start in a protected conversation")
        for term in (
            "New Repository", "Open Folder", "Clone from URL", "Project", "Run on",
            "Start from", "Agent", "Options", "Branch name", "Memo / Notes", "Create Workspace",
        ):
            with self.subTest(field=term):
                self.assertIn(f"**{term}**", fields)
        self.assertIn("working defaults", fields)
        self.assertIn("without reporting back", fields)
        self.assertLess(launch.index("Ask for approval"), launch.index("paste it once"))
        self.assertIn("before the first **Send**", launch)
        self.assertIn("out of the normal flow", launch)
        self.assertIsNone(re.search(r"`(?:pwd|git |codex |claude |orca )[^\n]*`", start))

    def test_execution_guides_share_the_protected_chat_entry(self):
        for path in (
            "skills/synora/SKILL.md",
            "skills/synora/references/bootstrap.md",
            "skills/synora/references/collaboration.md",
            "skills/synora/references/permissions.md",
        ):
            with self.subTest(document=path):
                self.assertIn("orca-bootstrap.md", read_document(path))

        references = ROOT / "skills/synora/references"
        for path in references.glob("*.md"):
            with self.subTest(document=path.name):
                self.assertNotIn("one screen at a time", path.read_text(encoding="utf-8").lower())

    def test_existing_project_route_is_available_before_new_project_setup(self):
        start = read_document("START.md")
        intake, _ = start.split("### New project setup", 1)
        self.assertIn("references/adoption.md", intake)
        self.assertIn("current environment", intake)
        self.assertIn("pending", intake)
        self.assertIn("references/adoption.md", read_document("skills/synora/SKILL.md"))

    def test_mobile_waiting_to_pair_is_addressed_before_workspace_setup(self):
        start = read_document("START.md")
        intake, workspace = start.split("### Give the project and workspace choices together", 1)
        self.assertIn("Connect a computer", intake)
        self.assertIn("AWS Console → EC2 → Instances", intake)
        self.assertIn("Tailscale is optional", intake)
        self.assertIn("remote-onboarding.md", intake)
        self.assertIn("selected Orca host and its connection work", workspace)


if __name__ == "__main__":
    unittest.main()
