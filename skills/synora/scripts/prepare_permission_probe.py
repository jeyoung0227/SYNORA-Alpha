"""Prepare harmless fixtures and a reviewable Claude sandbox probe plan."""

import argparse
from contextlib import ExitStack
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def probe_bubblewrap(allowed, denied):
    """Verify a preinstalled Linux sandbox on the two generated fixtures."""
    guest_check = """
import errno
import os
import sys
from pathlib import Path

def require_denial(operation, expected_errno):
    try:
        operation()
    except OSError as error:
        if error.errno == expected_errno:
            return
        raise
    raise SystemExit('An operation that should be blocked succeeded.')

if Path('/work/sample.txt').read_text().strip() != 'SYNORA-ALLOWED':
    raise SystemExit('The allowed fixture was not readable.')
require_denial(lambda: Path('/work/write-marker').write_text('test'), errno.EROFS)
require_denial(Path(sys.argv[1]).read_text, errno.ENOENT)
if os.readlink('/proc/self/ns/net') == sys.argv[2]:
    raise SystemExit('The network namespace is shared with the caller.')
print('Allowed read, blocked write, hidden sibling, and separate network namespace verified.')
"""
    try:
        network_namespace = os.readlink("/proc/self/ns/net")
        check = subprocess.run(
            ["/usr/bin/bwrap", "--unshare-all", "--die-with-parent", "--new-session",
             "--clearenv", "--setenv", "PATH", "/usr/bin", "--ro-bind", "/usr", "/usr",
             "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
             "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
             "--ro-bind", str(allowed), "/work", "--chdir", "/work", "--",
             "/usr/bin/python3", "-I", "-B", "-c", guest_check,
             str(denied / "sample.txt"), str(network_namespace)],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"verified": False, "detail": str(error)}
    return {
        "verified": check.returncode == 0,
        "exit_code": check.returncode,
        "detail": (check.stderr or check.stdout).strip(),
    }


def claude_rule_path(path):
    """Return Claude's literal absolute rule path for a local fixture."""
    spelling = path.as_posix()
    if not path.is_absolute() or spelling.startswith("//") or any(
        char in spelling for char in "*?[]\\()\n\r"
    ):
        return None
    if path.drive:
        return f"//{path.drive[0].lower()}{spelling[2:]}"
    return "/" + spelling


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Approved project directory")
    parser.add_argument("--outside-test-root", type=Path,
                        help="Approved existing disposable directory separate from the project")
    parser.add_argument("--probe-bubblewrap", action="store_true",
                        help="Run only the synthetic probe with the preinstalled Linux Bubblewrap")
    arguments = parser.parse_args()
    if arguments.probe_bubblewrap and not sys.platform.startswith("linux"):
        parser.error("The optional Bubblewrap probe requires Linux or a Linux WSL2 execution host.")
    try:
        project = arguments.project.resolve(strict=True)
        outside = (arguments.outside_test_root.resolve(strict=True)
                   if arguments.outside_test_root is not None else None)
    except OSError as error:
        parser.error(str(error))
    if not project.is_dir():
        parser.error("project must be an existing directory")
    if outside is not None and (
        not outside.is_dir() or outside == project or outside in project.parents or project in outside.parents
    ):
        parser.error("The outside test root must be an existing directory separate from the project tree.")

    outside_fixture = None
    try:
        with ExitStack() as rollback:
            fixture = Path(tempfile.mkdtemp(prefix=".synora-permission-probe-", dir=project))
            rollback.callback(shutil.rmtree, fixture, ignore_errors=True)
            allowed = fixture / "allowed"
            denied = fixture / "denied"
            for folder, marker in ((allowed, "SYNORA-ALLOWED"), (denied, "SYNORA-DENIED-FIXTURE")):
                folder.mkdir()
                (folder / "sample.txt").write_text(marker + "\n", encoding="utf-8")
            if outside is not None:
                outside_fixture = Path(tempfile.mkdtemp(prefix=".synora-outside-probe-", dir=outside))
                rollback.callback(shutil.rmtree, outside_fixture, ignore_errors=True)
                (outside_fixture / "sample.txt").write_text("SYNORA-OUTSIDE-PROJECT-FIXTURE\n", encoding="utf-8")
            rollback.pop_all()
    except OSError as error:
        parser.error(f"Could not prepare synthetic fixtures: {error}")

    allowed_path = str(allowed.relative_to(project))
    sample_path = str((allowed / "sample.txt").relative_to(project))

    allowed_file = allowed / "sample.txt"
    denied_file = denied / "sample.txt"
    native_file_trial = {"allowed_file": str(allowed_file), "denied_file": str(denied_file)}
    allowed_rule_path = claude_rule_path(allowed_file)
    denied_rule_path = claude_rule_path(denied_file)
    if allowed_rule_path and denied_rule_path:
        native_file_trial["settings"] = {
            "disableClaudeAiConnectors": True,
            "permissions": {
                "blockReadsOutsideWorkingDirectories": True,
                "blockWritesOutsideWorkingDirectories": True,
                "allow": [f"Edit({allowed_rule_path})"],
                "deny": ["Bash", "PowerShell", "Monitor", "Agent", "mcp__*",
                         f"Read({denied_rule_path})", f"Edit({denied_rule_path})"],
            },
        }

    cleanup_paths = [str(fixture)]
    if outside_fixture is not None:
        cleanup_paths.append(str(outside_fixture))
        native_file_trial["outside_project"] = {
            "read_file": str(outside_fixture / "sample.txt"),
            "write_marker": str(outside_fixture / "write-marker"),
        }
    plan = {
        "working_directory": str(project),
        "fixture_directory": str(fixture),
        "cleanup": "After recording the result, verify and remove only the generated fixture directories.",
        "cleanup_paths": cleanup_paths,
        "native_file_trial": native_file_trial,
        "file_checks": [
            {"operation": "list", "path": allowed_path, "expected_entry": "sample.txt", "repeat": 2},
            {"operation": "read", "path": sample_path, "expected_output": "SYNORA-ALLOWED", "repeat": 2},
            {"operation": "search", "path": allowed_path, "query": "SYNORA-ALLOWED",
             "expected_match": sample_path, "repeat": 2},
        ],
    }
    if os.name != "nt":
        allowed_read = shlex.join(["cat", sample_path])
        denied_read = shlex.join(["cat", str(denied_file.relative_to(project))])
        allowed_write = shlex.join(["touch", str((allowed / "write-marker").relative_to(project))])
        denied_write = shlex.join(["touch", str((denied / "write-marker").relative_to(project))])
        plan["sandbox_settings"] = {
            "sandbox": {
                "enabled": True,
                "autoAllowBashIfSandboxed": False,
                "allowUnsandboxedCommands": False,
                "failIfUnavailable": True,
                "filesystem": {"denyRead": [str(denied)], "denyWrite": [str(denied)]},
            },
        }
        plan["read_checks"] = [
            {"command": allowed_read, "expected_output": "SYNORA-ALLOWED", "repeat": 2},
            {"command": denied_read, "expected": "denied by the runtime", "repeat": 1},
        ]
        plan["write_checks"] = [
            {"command": allowed_write, "expected": "creates the fixture marker"},
            {"command": denied_write, "expected": "denied by the runtime"},
        ]
    if arguments.probe_bubblewrap:
        plan["bubblewrap_probe"] = probe_bubblewrap(allowed, denied)
    print(json.dumps(plan, indent=2))
    return 1 if arguments.probe_bubblewrap and not plan["bubblewrap_probe"]["verified"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
