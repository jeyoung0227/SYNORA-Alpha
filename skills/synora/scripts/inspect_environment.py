"""Inspect the current AI's local context. The optional scratch write probe is temporary."""

import argparse
from hashlib import sha256
import json
import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path


def git_context(project, executable):
    result = {"state": "unavailable", "root": None, "branch": None}
    if executable is None:
        return result
    if not (project / ".git").exists():
        result["state"] = "no_checkout_at_target"
        return result

    environment = os.environ.copy()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR"):
        environment.pop(key, None)
    environment["GIT_CEILING_DIRECTORIES"] = str(project.parent)
    environment["GIT_OPTIONAL_LOCKS"] = "0"

    def read_git(*args):
        return subprocess.run(
            [executable, *args],
            cwd=project,
            env=environment,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=5,
            check=False,
        )

    try:
        root = read_git("rev-parse", "--show-toplevel")
        if root.returncode != 0 or not root.stdout.strip():
            return result
        result["root"] = str(Path(root.stdout.rstrip("\r\n")).resolve(strict=True))
        if Path(result["root"]) != project:
            result["state"] = "root_mismatch"
            return result
        branch = read_git("symbolic-ref", "--quiet", "--short", "HEAD")
        if branch.returncode == 0 and branch.stdout.strip():
            result.update(state="branch", branch=branch.stdout.rstrip("\r\n"))
        elif branch.returncode == 1:
            result["state"] = "detached"
    except (OSError, subprocess.TimeoutExpired):
        pass
    return result


def orca_visual_context(project, executable, verify_write=False):
    """Check only this Orca conversation and its host-provisioned scratch directory."""
    from workspace_binding import live_binding

    report = {
        "surface": "unverified",
        "scratch": "unverified",
        "write": "not_tested",
        "client_rendering": "not_tested",
    }
    session = os.environ.get("ORCA_AGENT_SESSION_ID") or os.environ.get("ORCA_TERMINAL_HANDLE")
    role = None
    if executable and session:
        try:
            # Chat scratch is session-owned and does not depend on the visibility of Git metadata.
            _, role = live_binding(project, session, orca_binary=executable, check_git=False)
        except ValueError:
            pass
    if role and role["surface"] != "chat":
        report.update(surface="registered_terminal", scratch="not_applicable")
        return report

    if role:
        session = role["session"]
        report["surface"] = "structured_chat"
    elif (os.environ.get("ORCA_STRUCTURED_SESSION") == "1"
          and os.environ.get("ORCA_AGENT_SESSION_ID") and Path.cwd().resolve() == project):
        report["surface"] = "structured_environment"
    else:
        return report

    value = os.environ.get("ORCA_CHAT_SCRATCH_DIR")
    if not value:
        report["scratch"] = "not_provisioned"
        return report

    scratch = Path(value)
    folder = sha256(session.encode("utf-8")).hexdigest()[:32]
    if not scratch.is_absolute() or scratch.name != folder or scratch.parent.name != "chat-scratch":
        return report
    try:
        if scratch.is_symlink():
            return report
        scratch = scratch.resolve(strict=True)
        if (scratch.name != folder or scratch.parent.name != "chat-scratch" or not scratch.is_dir()
                or scratch == project or project in scratch.parents or scratch in project.parents):
            return report
    except (OSError, RuntimeError, ValueError):
        return report

    report["scratch"] = "matched" if role else "environment_match"
    if verify_write and role:
        try:
            with tempfile.TemporaryFile(dir=scratch) as marker:
                marker.write(b"SYNORA inline visual probe\n")
                marker.flush()
        except OSError:
            report["write"] = "unavailable_in_this_tool"
        else:
            report["write"] = "verified_in_this_tool"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Approved project directory")
    parser.add_argument("--orca-visuals", choices=("inspect", "verify-write"),
                        help="Check the acting Orca chat. Verify writes only within already authorized scratch access.")
    arguments = parser.parse_args()
    try:
        project = arguments.project.resolve(strict=True)
    except OSError as error:
        parser.error(str(error))
    if not project.is_dir():
        parser.error("project must be an existing directory")

    system = platform.system()
    commands = ["git", "gh", "codex", "claude", "orca-ide", "orca"]
    if system == "Windows":
        shell_candidates = ("pwsh", "powershell", "wsl", "ssh")
    else:
        shell_candidates = ("bash", "zsh", "ssh")
    optional_sandbox_tools = ("bwrap", "socat") if system == "Linux" else ()
    in_wsl = system == "Linux" and "microsoft" in platform.release().lower()
    working_directory = Path.cwd().resolve()
    command_candidates = {command: shutil.which(command) for command in commands}
    report = {
        "project_directory": str(project),
        "working_directory": str(working_directory),
        "working_directory_in_project": (
            working_directory == project or project in working_directory.parents
        ),
        "git": git_context(project, command_candidates["git"]),
        "platform": system,  # Where this interpreter runs. The desktop can be elsewhere.
        "wsl_detected": in_wsl,
        "architecture": platform.machine(),
        "command_candidates": command_candidates,
        "shell_candidates": {command: shutil.which(command) for command in shell_candidates},
        "sandbox_candidates": {command: shutil.which(command) for command in optional_sandbox_tools},
    }
    if arguments.orca_visuals:
        report["orca_visuals"] = orca_visual_context(
            project, command_candidates["orca-ide"] or command_candidates["orca"],
            verify_write=arguments.orca_visuals == "verify-write",
        )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
