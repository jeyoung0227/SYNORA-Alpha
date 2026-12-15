"""Check the live Orca target before writing a checkpoint or preparing a Goal."""

import json
import os
from pathlib import Path
import shutil
import subprocess


BINDING_FILE = ".synora-workspace.json"


def read_orca(binary, *arguments):
    command = [binary, *arguments, "--environment", "local", "--json"]
    try:
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                                timeout=8, check=False)
        response = json.loads(result.stdout)
    except (OSError, subprocess.TimeoutExpired, ValueError) as error:
        raise ValueError("Could not read the local Orca registration.") from error
    if not isinstance(response, dict) or result.returncode or response.get("ok") is not True:
        raise ValueError("Orca did not confirm the requested workspace or session registration.")
    try:
        runtime = response["_meta"]["runtimeId"]
        data = response["result"]
    except (KeyError, TypeError) as error:
        raise ValueError("Orca did not identify the responding runtime.") from error
    if not isinstance(runtime, str) or not runtime or not isinstance(data, dict):
        raise ValueError("Orca returned an incomplete registration.")
    return runtime, data


def live_binding(project, session, *, peer=None, expect_architect=False, orca_binary=None,
                 check_git=True):
    if Path.cwd().resolve() != project:
        raise ValueError("Run this check from the intended conversation's workspace root.")
    binary = orca_binary or shutil.which("orca-ide") or shutil.which("orca")
    if not binary:
        raise ValueError("No local Orca command is available from this execution host.")
    runtime, result = read_orca(binary, "worktree", "show", "--worktree", f"path:{project}")
    workspace = result.get("worktree") or {}
    if not isinstance(workspace, dict) or not workspace.get("path"):
        raise ValueError("The runtime returned no exact workspace path.")
    if Path(workspace["path"]).resolve() != project or workspace.get("hostId") != "local":
        raise ValueError("The exact registered path and execution host do not match this checkout.")
    git = workspace.get("git")
    if git and check_git:
        from inspect_environment import git_context

        actual = git_context(project, shutil.which("git"))
        branch = f"refs/heads/{actual['branch']}" if actual["state"] == "branch" else ""
        if (not isinstance(git, dict) or actual["root"] != str(project)
                or branch != (git.get("branch") or "")):
            raise ValueError("The actual Git checkout or branch does not match Orca's registration.")

    binding = {
        "version": 1,
        "checkout": str(project),
        "host": workspace.get("hostId"),
        "repository": workspace.get("repoId"),
        "workspace": workspace.get("id"),
        "workspace_instance": workspace.get("instanceId"),
    }
    if any(not value for value in binding.values()):
        raise ValueError("The runtime did not supply stable project and workspace identities.")
    caller_workspace = os.environ.get("ORCA_WORKTREE_ID")
    if caller_workspace and caller_workspace != binding["workspace"]:
        raise ValueError("The current Orca execution session belongs to a different workspace.")

    terminals = None

    def workspace_terminals():
        nonlocal terminals
        if terminals is not None:
            return terminals
        host, result = read_orca(binary, "terminal", "list", "--worktree", f"id:{binding['workspace']}")
        if host != runtime:
            raise ValueError("The Orca runtime changed during the workspace check.")
        terminals = [
            row for row in result.get("terminals", [])
            if row.get("worktreeId") == binding["workspace"] and row.get("connected")
            and not row.get("orphaned") and row.get("tabId") and row.get("leafId")
        ]
        return terminals

    def read_role(value):
        if value.startswith("term_"):
            rows = [row for row in workspace_terminals() if row.get("handle") == value
                    and row.get("agentIdentity") in ("codex", "claude") and row.get("incarnationId")]
            if len(rows) != 1:
                raise ValueError("The terminal role is not running in the intended workspace.")
            row = rows[0]
            return value, {"agent": row["agentIdentity"], "kind": "terminal",
                           "paneKey": f"{row['tabId']}:{row['leafId']}",
                           "incarnation": row["incarnationId"]}
        prefix = "orca_session_id:"
        identifier = value[len(prefix):] if value.startswith(prefix) else value
        if not identifier or identifier.startswith("-"):
            raise ValueError("Supply an Orca session ID from the scoped agent inventory.")
        host, result = read_orca(binary, "agent", "show", f"orca_session_id:{identifier}")
        places = result.get("places")
        if (host != runtime or result.get("orcaSessionId") != identifier
                or not isinstance(places, list) or len(places) != 1):
            raise ValueError("The role must have exactly one registered place on this runtime.")
        place = places[0]
        if (not isinstance(place, dict) or place.get("worktreeId") != binding["workspace"]
                or place.get("hostId") != binding["host"]
                or place.get("agent") not in ("codex", "claude")):
            raise ValueError("The role is not registered in the intended workspace and execution host.")
        if place.get("kind") == "terminal":
            live = [row for row in workspace_terminals()
                    if f"{row['tabId']}:{row['leafId']}" == place.get("paneKey")
                    and row.get("agentIdentity") == place["agent"]]
            if len(live) != 1:
                raise ValueError("The registered role is not running in its recorded terminal.")
        elif place.get("kind") != "chat":
            raise ValueError("Orca returned an unrecognized role surface.")
        return identifier, place

    identifier, place = read_role(session)
    if expect_architect and place["agent"] != "codex":
        raise ValueError("Prepare the Goal from the bound Codex Architect conversation.")
    if expect_architect and place.get("incarnation"):
        raise ValueError("Verify the persisted Orca session ID before preparing a Goal from this role.")
    if place["kind"] == "chat":
        if (os.environ.get("ORCA_STRUCTURED_SESSION") != "1"
                or os.environ.get("ORCA_AGENT_SESSION_ID") != identifier):
            raise ValueError("The supplied session ID does not match the acting Orca Chat.")
    else:
        terminal = os.environ.get("ORCA_TERMINAL_HANDLE")
        rows = [row for row in workspace_terminals() if row.get("handle") == terminal]
        if len(rows) != 1:
            raise ValueError("The acting Orca terminal is not live in the intended workspace.")
        row = rows[0]
        if place.get("paneKey") != f"{row['tabId']}:{row['leafId']}":
            raise ValueError("The supplied session ID does not belong to the acting Orca pane.")
    evidence = {"session": identifier, "agent": place["agent"], "surface": place.get("kind"),
                "identity_kind": "terminal_handle" if place.get("incarnation") else "orca_session"}
    if place.get("incarnation"):
        evidence["incarnation"] = place["incarnation"]
    if peer:
        peer_id, peer_place = read_role(peer)
        if peer_id == identifier or peer_place["agent"] == place["agent"]:
            raise ValueError("The Architect and Co-architect must be distinct registered roles.")
        evidence["peer"] = {
            "session": peer_id, "agent": peer_place["agent"],
            "identity_kind": "terminal_handle" if peer_place.get("incarnation") else "orca_session",
        }
    return binding, evidence


def add_binding_arguments(parser):
    entry = parser.add_mutually_exclusive_group()
    entry.add_argument("--orca-session", help="Orca session ID for the acting conversation")
    entry.add_argument("--standalone", action="store_true",
                       help="Explicitly work in a non-Orca project without an Orca binding")
    parser.add_argument("--orca-peer", help="Optionally verify the other registered role")


def binding_for(project, arguments, *, expect_architect=False):
    if arguments.orca_peer and not arguments.orca_session:
        raise ValueError("Supply --orca-session before checking the peer role.")
    if arguments.orca_session:
        return live_binding(project, arguments.orca_session, peer=arguments.orca_peer,
                            expect_architect=expect_architect)
    if os.path.lexists(project / BINDING_FILE):
        raise ValueError("This checkpoint is Orca-bound. Verify its current session before continuing.")
    if not arguments.standalone and any(os.environ.get(key) for key in (
            "ORCA_WORKTREE_ID", "ORCA_AGENT_SESSION_ID", "ORCA_TERMINAL_HANDLE")):
        raise ValueError("Verify the acting Orca session, or explicitly select the non-Orca route.")
    return None, None


def binding_bytes(binding):
    return (json.dumps(binding, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
