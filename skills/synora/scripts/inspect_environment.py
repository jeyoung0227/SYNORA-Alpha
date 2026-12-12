"""Inspect the current AI's local context with no writes or network calls."""

import argparse
import json
import os
import platform
import shutil
import subprocess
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Approved project directory")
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
    print(json.dumps({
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
    }, indent=2))


if __name__ == "__main__":
    main()
