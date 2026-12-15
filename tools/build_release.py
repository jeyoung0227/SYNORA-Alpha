"""Build a local SYNORA release archive from the reviewed reusable files."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
RELEASE_FILES = (
    ".github/ISSUE_TEMPLATE/alpha-test.md",
    ".github/ISSUE_TEMPLATE/bug-report.md",
    "LICENSE",
    "README.md",
    "RELEASE_NOTES.md",
    "START.md",
    "skills/synora/SKILL.md",
    "skills/synora/assets/claude-file-session.example.json",
    "skills/synora/assets/claude-session.example.json",
    "skills/synora/assets/codex-project.example.toml",
    "skills/synora/assets/handoff.example.md",
    "skills/synora/assets/mcp-empty.example.json",
    "skills/synora/references/adoption.md",
    "skills/synora/references/alignment.md",
    "skills/synora/references/bootstrap.md",
    "skills/synora/references/collaboration.md",
    "skills/synora/references/communication.md",
    "skills/synora/references/environments.md",
    "skills/synora/references/goals.md",
    "skills/synora/references/lifecycle.md",
    "skills/synora/references/methodology.md",
    "skills/synora/references/observer.md",
    "skills/synora/references/orca-bootstrap.md",
    "skills/synora/references/permissions.md",
    "skills/synora/references/readiness.md",
    "skills/synora/references/remote-onboarding.md",
    "skills/synora/references/runtime-pilot.md",
    "skills/synora/references/user-intervention.md",
    "skills/synora/scripts/assess_readiness.py",
    "skills/synora/scripts/check_acceptance.py",
    "skills/synora/scripts/check_continuity.py",
    "skills/synora/scripts/check_lifecycle.py",
    "skills/synora/scripts/check_user_reply.py",
    "skills/synora/scripts/initialize_project.py",
    "skills/synora/scripts/inspect_environment.py",
    "skills/synora/scripts/prepare_goal.py",
    "skills/synora/scripts/prepare_observer.py",
    "skills/synora/scripts/prepare_permission_probe.py",
    "skills/synora/scripts/workspace_binding.py",
    "tests/test_assess_readiness.py",
    "tests/test_check_acceptance.py",
    "tests/test_bootstrap_guidance.py",
    "tests/test_check_continuity.py",
    "tests/test_check_lifecycle.py",
    "tests/test_check_user_reply.py",
    "tests/test_initialize_project.py",
    "tests/test_prepare_observer.py",
    "tests/test_permission_probe.py",
    "tests/test_prepare_goal.py",
    "tests/test_workspace_binding.py",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New ZIP file in an existing output directory")
    arguments = parser.parse_args()
    try:
        contents = {}
        for name in RELEASE_FILES:
            source = ROOT / name
            if source.resolve(strict=True) != source or not source.is_file():
                raise ValueError(f"Expected a regular, non-linked release file: {name}")
            contents[name] = source.read_bytes()
        with ZipFile(arguments.output, "x") as archive:
            for name, data in sorted(contents.items()):
                item = ZipInfo(name)
                item.external_attr = 0o100644 << 16
                archive.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(arguments.output.resolve())


if __name__ == "__main__":
    main()
