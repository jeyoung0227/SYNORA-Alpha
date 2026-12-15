"""Plan or create SYNORA's local project instructions and checkpoint."""

import argparse
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path


CHECKPOINT = "SYNORA.md"
CHECKPOINT_HEADER = b"<!-- SYNORA checkpoint v1 -->\n"
HANDOFF_HEADER = "<!-- SYNORA handoff v1 -->"
SECRET_MARKER = re.compile(
    r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----|(?:gh[pousr]_|github_pat_|sk-ant-|sk-proj-)[A-Za-z0-9_-]{10,}"
)
LEGACY_PROJECT_INSTRUCTIONS = """# Project instructions

Read `SYNORA.md` before starting or resuming work. Check existing decisions and the active operating mode before asking the user to decide again. The project record describes intent and evidence. Runtime settings and provider authorization govern tool access.

Use confirmed project sessions for direct collaboration. Keep implementation and independent verification with different agents for the same change. Continue authorized independent work when a specific task is waiting, within the agreed resource limits.

For a recurring prompt, find the reason in the running tool and reuse existing approval where the tool supports it. Use the smallest supported configuration and keep mandatory consent with the user. Record material decisions and verification evidence in the existing project record.
"""
METHOD_PROJECT_INSTRUCTIONS = LEGACY_PROJECT_INSTRUCTIONS + """
Proactively investigate domain questions and compare independent views. Make and revise choices within the recorded research delegation. Return implementation discoveries that affect meaning to the design peers for judgment. Ask the user when adoption would change a reserved decision or exceed the delegation.

For changes that affect domain meaning, carry the governing decision and expected output into the implementation task. Record independent findings for the relevant domain, intent, technical, and interpretation checks. Link the actual reviewed artifact and keep unresolved evidence separate from approval or task completion.
"""
GUIDED_PROJECT_INSTRUCTIONS = METHOD_PROJECT_INSTRUCTIONS + """

Guide researchers new to AI development in every mode while preserving the depth of scientific discussion. Keep the project roadmap, current phase, separate setup and development Goals, actual state, next AI work, and any necessary user action in SYNORA.md or the established project record. Use these facts in major progress reports. Verify native state before promising automatic work. Explain what a gap affects and who resolves it. Handle authorized orchestration notices yourself.
"""

CONTINUITY_PROJECT_INSTRUCTIONS = GUIDED_PROJECT_INSTRUCTIONS + """
Follow the SYNORA Skill's development continuity check before ending a development turn. After setup or review, take the next delegated action now or verify that the bound native Goal will carry it. Use the project record to preserve explicit user decisions, blocking evidence and completed outcomes.
"""

OUTPUT_PROJECT_INSTRUCTIONS = CONTINUITY_PROJECT_INSTRUCTIONS + """
Start from the agreed final output and the work it needs. Connect each milestone and material decision to an observable result. Resolve choices within the recorded intent and delegation. After a reserved decision is answered, begin the work it unlocks. Use the SYNORA communication guide to present consequential changes in the reply itself.
"""

PROJECT_INSTRUCTIONS = OUTPUT_PROJECT_INSTRUCTIONS + """
Trace the agreed release requirements to implementation and verification. Retain the approved acceptance baseline and observed artifacts. Close only the bounded milestone when more product work remains. Select an eligible unmet requirement and take its next authorized action. Use the product acceptance check before reporting completion.
"""

def file_state(path, expected, *, adopt=False, legacy=()):
    try:
        initial = path.lstat()
    except FileNotFoundError:
        return "create"
    except OSError:
        return "review"

    reparse_point = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    if not stat.S_ISREG(initial.st_mode) or getattr(initial, "st_file_attributes", 0) & reparse_point:
        return "review"

    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    flags |= getattr(os, "O_BINARY", 0)
    try:
        with os.fdopen(os.open(path, flags), "rb") as stream:
            opened = os.fstat(stream.fileno())
            current = path.lstat()
            if not stat.S_ISREG(opened.st_mode) or not stat.S_ISREG(current.st_mode):
                return "review"
            if getattr(current, "st_file_attributes", 0) & reparse_point:
                return "review"
            if not os.path.samestat(initial, current):
                return "review"
            if opened.st_ino and initial.st_ino and not os.path.samestat(initial, opened):
                return "review"
            if path.name == CHECKPOINT:
                existing = stream.readline(len(CHECKPOINT_HEADER) + 1)
                matches = existing.replace(b"\r\n", b"\n") == CHECKPOINT_HEADER
            else:
                existing = stream.read(len(expected) + expected.count(b"\n") + 1)
                normalized = existing.replace(b"\r\n", b"\n")
                if normalized in legacy:
                    return "keep_existing"
                matches = normalized == expected
    except OSError:
        return "review"
    if matches:
        return "keep"
    return "keep_existing" if adopt else "review"


def create_file(path, contents):
    descriptor, name = tempfile.mkstemp(prefix=".synora-init-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(contents)
        if os.name == "nt":
            os.rename(name, path)  # Windows raises FileExistsError for an existing destination.
        else:
            os.link(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def initial_checkpoint(brief_file, handoff_file):
    brief = brief_file.read_text(encoding="utf-8-sig").strip() if brief_file else ""
    handoff = ""
    if handoff_file:
        if handoff_file == "-":
            text = sys.stdin.buffer.read().decode("utf-8-sig").strip()
        else:
            text = Path(handoff_file).read_text(encoding="utf-8-sig").strip()
        first, _, rest = text.partition("\n")
        if first.strip().lower() in {"```", "```markdown", "```md"} and rest.endswith("\n```"):
            text = rest.rpartition("\n```")[0]
        header, _, handoff = text.partition("\n")
        if header.strip() != HANDOFF_HEADER or not handoff.strip():
            raise ValueError("Use a nonempty SYNORA handoff v1 file.")
    if SECRET_MARKER.search(brief) or SECRET_MARKER.search(handoff):
        raise ValueError("Remove token or private-key material from the project context before importing it.")
    content = f"""# SYNORA project checkpoint

## Project brief

{brief or ("See the incoming handoff below." if handoff else "Project purpose to confirm with the user.")}

## Final Product Objective

Record or reference the latest product proposal or approved deliverable, its purpose, intended users and real use, main components, what people will see or receive, scientific meaning and limits, and evidence that would establish completion. While agreement is pending, record the product shown to the researcher and the next unresolved decision. After assent, keep the accepted revision, approved mock and actual approval reference. This objective remains across operating modes and native Goal changes.

## Requirement acceptance

Recover the release scope and acceptance criteria from the Charter, Handoff and decisions. Include functions, data coverage and quality, scientific meaning, independent and technical verification, use and delivery as applicable. Record the agreed baseline and its approval reference using the Skill's acceptance format. Keep the approved digest with the decision record. Track each requirement's reason and intent, component, implementation, verification evidence, next work and blocker. Approved deferrals keep the original requirement visible. This template verifies no requirements.

## Product lifecycle and resource boundaries

Keep the mock, intent, critical feasibility evidence and approved resource agreement in the baseline. Track currently admitted work, shared resource reservations, actual usage evidence, material changes, and any user or budget pause here or in the existing scoped work records. At resume, recover the existing Goal, cohort, requirements and incomplete tasks. Verify recorded decisions and live states separately.

## Research intent and delegation

Recover the domain question, reasons, assumptions, and the claims outputs should support or avoid. Reuse existing records or link them here. Confirm only consequential gaps. Separate delegated research and method choices, decisions reserved for the user, verified evidence, hypotheses, and open disagreements.

## Decisions and review evidence

Keep or link the current material decisions, rationale, alternatives, attribution, and interpretation limits. For an affected implementation task, link the decision, expected behavior or output, and relevant independent review findings. Link superseded decisions when new evidence changes the design. Preserve unresolved dissent and the next action or evidence needed.

## Operating mode

Mode 2 is the default for new projects. Reuse an existing agreed participation mode when adopting a project. Pursue independent research and development within delegation in all modes. Ask the user before changing reserved decisions or extending the agreement.

## Development roadmap

Reuse or link the existing roadmap when adopting a project. Work backward from what people need to see, receive or infer. Map each output or component to the decisions, evidence and implementation it needs. Record the current phase, component, visible effect, completion evidence and next eligible work. Use observed progress rather than assigning a percentage. Reconcile against existing work during adoption.

| Phase | State | Completion condition and evidence |
| --- | --- | --- |
| Development setup | Pending verification | Verify the required protected execution and collaboration for the work. Local files alone establish only the local setup step. |

## Project Goal and continuation

- **Setup or verification Goal** — record any bounded setup test, its actual state and result.
- **Development Goal** — activation not verified by the initializer. Record the current or next agreed project outcome, its roadmap phase, scope, what the AI will do, decisions reserved for the user, completion conditions and limits.
- **Continuation** — record the verified Architect thread and native state, any associated Orca Run, the observed follow-up, the next eligible action and what would stop it. Check this live after resuming. A finished setup test leaves the development Goal to be checked separately.
- **Current decision** — record the scope, reasoning and the next concrete action it unlocks. Check continuity after setup, a decision answer and material results. Keep native milestone completion separate from verified product completion.

## Independent reporting

On entry to Mode 3, offer a separate read-only Project Observer, or offer it in other modes on request. Reuse a verified matching reporting task. Record the approved sources, cadence and observed coverage only if the user chooses it. Keep private task links and account details out of shared project documents.

## Setup evidence

Local project files prepared. Runtime permissions, tool connections, and collaboration checks are pending.

Record each capability's observed state, evidence, and next step. A Mode choice does not establish readiness.

- Bootstrap — record the host, checkout, branch and exact workspace identity, first protected conversation, and imported checkpoint.
- Communication — record a readable comparison in the user conversation, its visual format, and observed rendering or fallback. Track scratch writes and interaction separately when relevant.
- Collaboration — record both registered role sessions, models, surfaces and shared checkpoint revision. Link the actual round trip, independent review scope and artifact, and Task completion.
- Goal — record actual activation on the Architect thread and its observed continuation after the Task.
- Permissions — record each role's verified prelaunch protection, actual allowed and refused operations, and any required authentication or external access gaps.

## Open issues and next action

For each material issue, record what is known or still to verify, affected work, who can resolve it, and the smallest useful next step. Identify what can proceed independently and any action or decision the researcher needs to take now.

## Resume here

Read the current decisions, their reasons and open disagreements. Verify the actual execution environment, decision scope and next eligible action before continuing.
"""
    if handoff:
        content += ("\n## Incoming handoff\n\nRead this for project context and previous progress. "
                    "Verify the target, setup evidence, and authorization in this execution environment.\n\n"
                    + handoff.strip() + "\n")
    return CHECKPOINT_HEADER + content.encode("utf-8")


def main():
    from workspace_binding import BINDING_FILE, add_binding_arguments, binding_bytes, binding_for

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Approved existing project directory")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--brief-file", type=Path, help="File containing the agreed project brief")
    source.add_argument("--handoff-file", help="SYNORA handoff file, or - for UTF-8 on stdin")
    parser.add_argument("--adopt-existing", action="store_true", help="Keep existing agent instruction files")
    parser.add_argument("--checkpoint-only", action="store_true", help="Do not create or inspect agent instruction files")
    parser.add_argument("--apply", action="store_true", help="Create the planned local files")
    add_binding_arguments(parser)
    arguments = parser.parse_args()
    try:
        project = arguments.project.resolve(strict=True)
    except OSError as error:
        parser.error(str(error))
    if not project.is_dir():
        parser.error("project must be an existing directory")

    try:
        binding, role = binding_for(project, arguments)
    except ValueError as error:
        print(json.dumps({"project_directory": str(project), "files": {}, "created": [],
                          "errors": [str(error)]}, indent=2))
        return 1

    files = {BINDING_FILE: binding_bytes(binding)} if binding else {}
    if not arguments.checkpoint_only:
        files.update({"AGENTS.md": PROJECT_INSTRUCTIONS.encode("utf-8"), "CLAUDE.md": b"@AGENTS.md\n"})
    files[CHECKPOINT] = CHECKPOINT_HEADER

    def inspect(name):
        return file_state(
            project / name,
            files[name],
            adopt=arguments.adopt_existing and name not in {CHECKPOINT, BINDING_FILE},
            legacy=(LEGACY_PROJECT_INSTRUCTIONS.encode("utf-8"),
                    METHOD_PROJECT_INSTRUCTIONS.encode("utf-8"),
                    GUIDED_PROJECT_INSTRUCTIONS.encode("utf-8"),
                    CONTINUITY_PROJECT_INSTRUCTIONS.encode("utf-8"),
                    OUTPUT_PROJECT_INSTRUCTIONS.encode("utf-8")) if name == "AGENTS.md" else (),
        )

    plan = {name: inspect(name) for name in files}
    result = {"project_directory": str(project), "files": plan, "created": [], "errors": []}
    if binding:
        result["workspace_binding"] = binding
        result["acting_role"] = role
        if plan[CHECKPOINT] == "keep" and plan[BINDING_FILE] == "create" and not arguments.adopt_existing:
            result["errors"].append("Review the existing checkpoint before attaching an Orca binding with --adopt-existing.")
    if arguments.checkpoint_only or "keep_existing" in plan.values():
        result["instruction_binding"] = "verify_existing_sessions_read_synora_checkpoint"
    if plan[CHECKPOINT] == "keep" and arguments.handoff_file:
        result["handoff"] = "review_with_existing_checkpoint"
        if arguments.apply:
            result["errors"].append("Reconcile the incoming handoff with the existing checkpoint before applying.")
    try:
        if plan[CHECKPOINT] == "create":
            files[CHECKPOINT] = initial_checkpoint(arguments.brief_file, arguments.handoff_file)
        if arguments.apply and not result["errors"]:
            if "review" in plan.values():
                result["errors"].append("Review existing conflicts before creating local files.")
            else:
                if binding and binding_for(project, arguments) != (binding, role):
                    raise ValueError("The acting role or workspace changed after initialization was planned.")
                for name, contents in files.items():
                    if plan[name] == "create":
                        try:
                            create_file(project / name, contents)
                        except FileExistsError:
                            if inspect(name) not in {"keep", "keep_existing"}:
                                raise
                        else:
                            result["created"].append(name)
    except (OSError, ValueError) as error:
        result["errors"].append(str(error))
    print(json.dumps(result, indent=2))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
