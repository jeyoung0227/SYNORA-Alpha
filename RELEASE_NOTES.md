# v0.1.6-alpha test candidate

This package is for a first-use Alpha trial. It builds on the private v0.1.5-alpha release and the later local Guided Development and Requirement-driven Completion changes.

- Start with a product proposal in the conversation. Show the input, workflow and result, revise the whole proposal with feedback, and ask once to start the agreed product. Reuse recorded approval during adoption.
- Record the accepted scope, actual approval, requirements and evidence in the existing project checkpoint. Bind a new product Goal to that baseline and read back the real native state. A prepared Goal, activation and observed follow-up are distinct.
- Keep an active Goal open while it owes agreed criteria. After a bounded milestone, choose eligible unmet work. A prototype or unapproved deferral leaves required criteria open. Product completion needs evidence against the agreed baseline.
- In every Mode, give connected setup steps when needed and explain what the researcher should do next. Keep decisions and concrete examples in the conversation, preserve attribution with plain-text sources, and keep internal Orca commands with the AI.
- Continue to use verified protected Chat and project-scoped collaboration. Effective permissions, first-use setup on the tester's machine, unconfigured coordinator setup and interactive visuals need their own checks.

The isolated Codex trial went from a provisional design in chat to a revised proposal and explicit start approval. It recorded the approved baseline, registered the matching native Goal, and produced a synthetic weekly report that passed the agreement's output checks. A separate boundary trial verified an active bound Goal starting a native follow-up turn without a new user message, regenerating the evidence, and passing acceptance before completion. Automated regressions and Claude's independent package review cover the new Goal preparation and completion decisions. These trials did not exercise first-time Orca setup on a separate installation.

# SYNORA v0.1.5-alpha

**Vibe Coding for Scientists** · Created by Jeyoung · [MIT License](LICENSE)

SYNORA helps researchers preserve the intent behind scientific software, develop it with independent AI collaborators, and verify the meaning of its outputs. This private Alpha candidate includes a browser-chat entry guide, one Agent Skill, and guidance for new and existing projects.

## Start a project

- **New project.** Share the private repository address with ChatGPT or Claude if it has access. Otherwise attach [START.md](START.md). Ask to start a project with SYNORA. The AI prepares the handoff, guides entry to a protected development Chat, and checks the configured workspace and capabilities. [New project guide](skills/synora/references/orca-bootstrap.md)
- **Existing project.** Give the execution AI the SYNORA package and ask it to apply SYNORA in the current workspace. It can reuse the project record, tools and verified collaboration already in place. [Adoption guide](skills/synora/references/adoption.md)

## Verified runtime path

The tested path is protected **Terminal-backed Chat** on a paired Linux Orca 1.4.288 host. In a separate development worktree, the researcher saw both role tabs and both Chat composers and confirmed a rendered comparison table in the GPT Chat. The two roles used the same checkpoint and revision. Orca recorded an independently authored Claude review and exact Task completion, and Codex started its next native Goal turn afterwards without another human message. Both original role identities and their context were recovered after reopening.

This path needs a verified, project-scoped AI coordinator. The first GPT Architect can coordinate when its execution surface has the required approved Orca controls. The pilot supplied that authority through an already authorized execution AI. A new strictly isolated Chat without Orca transport still needs a compatible coordinator route verified during setup. [Coordinator procedure](skills/synora/references/collaboration.md#establish-who-coordinates-a-fresh-project)

The release check matched the captured Orca Dispatch transcript and Task inventory to the persisted Codex Goal and its automatic post-Task turn. Setup readiness and Goal lifecycle are reported separately. [Verification guide](skills/synora/references/readiness.md)

## Remaining Alpha checks

- Interactive visuals inside Chat remain unverified. The tested workflow provides readable Markdown tables and text in the conversation.
- Full first-time setup from an ordinary browser Chat, automatic coordinator setup on an unconfigured host, and real-project adoption still need user trials. Windows, macOS, and other Orca host or client combinations need their own runtime checks.
- External Skills and scheduled Observer reports are optional. Their effective access, first scheduled run, and reporting behavior must be verified on the selected account and runtime. [Observer guide](skills/synora/references/observer.md)

Report the last step reached and any unexpected intervention through **Issues → New issue → Alpha test feedback** in the private repository or to the person who invited you.
