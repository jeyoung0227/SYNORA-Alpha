# Choose where the project will run

Before giving project or workspace instructions, establish where the researcher will sit, where the work will run, and where the files and history will live. Reuse facts from the conversation. For a new environment, show a simple proposal before asking a technical question. Use the researcher's language and give each component a purpose.

- **Control device.** The Mac, PC, iPad or phone where the researcher reads replies and controls work. For example, Orca on an iPad is the window into another computer.
- **Execution computer.** The device that stays available for the agents, runs the tools, and holds the working files. A server is a computer you can reach from elsewhere. Codex and Claude Code are the tools there that carry out the approved development. Explain whose account runs them and what happens when that computer sleeps or stops.
- **Code and history.** The working folder is on the execution computer. Git can keep the history there without an account. GitHub is an optional online location to keep or share a copy of that history. Using it has a separate access and privacy choice. Reuse an already approved repository for adoption.

For an iPad and a Linux server, show a version of this map in the first reply. Give one route and omit components the project does not need.

```text
iPad · Orca app for conversation and control
  ↕ authorized connection
Linux computer · Orca runs here, alongside Codex, Claude Code and project files
  ↕ optional
GitHub · online copy of code and change history
```

The Skill, handoff, project decisions, Modes and completion checks travel across routes. The installer, file paths, credentials and permissions belong to the execution computer. Setup helpers need Python 3.8 or newer there.

## Recommend a route

Use the simplest route that meets the stated needs. A computer the researcher already owns is usually the lowest-friction first trial. Mobile access to that computer depends on it remaining awake. A remote server can keep working while the researcher's device is off but takes more setup and may accrue charges. When the researcher chose a route, continue with it and ask only about the missing prerequisite that changes the next step.

A machine that runs other projects is a shared development environment for this choice, even if one person owns it. Check that the new project can use an authorized account and a separate protected workspace. Verify the relevant outside-project reads, writes, and service access before giving a new agent sensitive inputs or unattended work. Keep other projects' sessions, records, credentials and shared settings outside setup. Existing setup in another project may suggest which tools are installed. The execution AI verifies what this project can actually use.

| Situation | Recommend first |
| --- | --- |
| **A · Local desktop** | Install the official desktop app on the approved Mac, Windows or Linux computer. If the user is on that device, it can also run the agents and keep files. |
| **B · Desktop plus mobile** | Install and open Orca on the computer that will stay awake. Pair its mobile companion from the host. [Desktop and mobile steps](remote-onboarding.md#personal-computer-to-ipad-or-phone) |
| **C · Existing remote server** | Keep the existing server. Confirm expected account, approved connection and installed tools. For an iPad, use a full running Orca Server on that host rather than instructions that assume a separate desktop is running Orca. [Connect and prepare the server](remote-onboarding.md#open-the-existing-server) |
| **D · New AWS server plus mobile** | If a remote host is needed and none exists, explain AWS costs and agree on one instance and connection method before launch. [New AWS server](remote-onboarding.md#prepare-a-new-aws-server) |
| **E · Working development environment** | Skip installation and pairing that already work. Reuse the current authorized tools and proceed to the first protected conversation. |
| **F · Existing project** | [Adopt in place](adoption.md). Preserve the work, settings and history. Repair only missing capabilities that affect the work. |

If the iPad shows **Connect a computer** or asks for **Settings → Mobile** on a computer, it is asking to pair with an Orca that is already running somewhere. This screen alone cannot distinguish a missing runtime from one that has not been paired. Say which case the known facts support. If it is unclear whether the selected AWS instance exists, the next question is whether the researcher sees the instance under **AWS Console → EC2 → Instances** in the relevant region. If it exists already, start with the approved **Connect** route rather than new server provisioning or workspace creation. [Orca Mobile pairing](https://orca.dev/docs/mobile#pairing)

## Give the next setup actions

Keep the user's place in the sequence. Select the environment, prepare it where required, reach a protected first conversation, pass the Handoff for SYNORA bootstrap, then start approved product development. Project discovery can proceed during setup. Consent to prepare infrastructure, spend or change access is distinct from approval to develop the product.

In each major message summarize the proposed setup and current step. Give the exact device, screen or button, action, why it is needed, expected result and what to do next. Give an uninterrupted sequence for normal screens within the current step. Describe later stages briefly until their controls actually apply. If the user asks about a setup screen, resolve that obstacle before a detailed product question. Ask only for the text of a material mismatch when a choice actually changes. Where no execution AI exists, a small group of exact host-specific commands can be necessary. Use [the initial installation exception](bootstrap.md#when-the-host-has-no-execution-ai). Once the protected execution conversation can act, it checks the remaining facts and performs approved routine setup. The researcher does not relay diagnostics or secrets.

## Match the operating system

| Where the project runs | How to proceed |
| --- | --- |
| Windows directly | Start here for a simple project that can use Windows tools. Run Orca as a standard user and select its normal Windows project and PowerShell. Install the official Windows Codex CLI and Claude Code where missing. Claude Code can use PowerShell, or Git Bash with Git for Windows. Codex has native Windows process protections. Claude's native Windows shell has no built-in command sandbox, so use its verified file tools for routine edits and have the bounded Codex session run routine commands. Hold shell work when its required protection is unavailable even if the user can approve a prompt. [Orca terminal](https://github.com/stablyai/orca/blob/main/docs/site/content/docs/terminal.mdx) · [Codex Windows protection](https://learn.chatgpt.com/docs/windows/windows-sandbox) · [Claude Code setup](https://code.claude.com/docs/en/quickstart) |
| Linux inside Windows (WSL2) | Reuse an available WSL2 distribution when the project needs Linux tools or its verified protections. If installation is needed, explain that Windows adds a local Linux environment, can ask for administrator consent and a restart, and uses disk space. Confirm WSL **version 2**. In Orca use the installed version's WSL host or project route and confirm the selected distribution in the project. Keep Linux workflows in the Linux filesystem. Install and sign in to both CLIs and Git helpers there. Verify the Linux process protections and message routing. [Microsoft WSL setup](https://learn.microsoft.com/windows/wsl/install) · [Orca WSL hosts](https://orca.dev/docs/wsl-hosts) · [Codex on WSL2](https://learn.chatgpt.com/docs/windows/wsl) |
| An existing remote Linux host | Use this when a suitable approved host already exists and the project needs it. Orca can run on Windows, macOS, or Linux while the remote host runs the agents and holds project files and their credentials. Use the selected host in Orca's SSH or paired-host workflow. On first SSH connect Orca can install a managed component there. Confirm the owner and approved account, consent to that change and any data transfer, and use existing sign-in flows. Verify host-scoped CLI control, message delivery, and workload protection. [Orca SSH worktrees](https://orca.dev/docs/ssh) |
| macOS locally | Reuse the project and tools on the Mac. Select the official Orca installer for Apple Silicon or Intel. Use the macOS Codex and Claude Code installers as needed. Both providers document built-in macOS process protections. Verify the actual restricted boundaries and approval behavior. [Orca installation](https://github.com/stablyai/orca/blob/main/docs/site/content/docs/install.mdx) · [Codex approvals and protection](https://learn.chatgpt.com/docs/agent-approvals-security) · [Claude protection](https://code.claude.com/docs/en/sandboxing) |
| Linux locally | Use Orca's package for the installed distribution and CPU, and install the Linux agent CLIs only if missing. Verify the tools and filesystem on that host. Native shell protection can depend on host support for Linux isolation. The separate Bubblewrap test runner is one optional Linux route. [Orca installation](https://github.com/stablyai/orca/blob/main/docs/site/content/docs/install.mdx) · [Claude Linux protection](https://code.claude.com/docs/en/sandboxing) |

Use the simplest suitable existing route. For work computers follow their administrator's policies. For unattended work verify the selected host can remain available, runtime permissions are effective, and budget and stop controls are clear. Buying or configuring a new server requires its own approval.

An existing server with missing launch controls or a failed sandbox stays on that route while the AI checks the [in-place protection options](permissions.md#reuse-the-environment-and-protect-the-work). Do not apply the new AWS route to a permission problem. On mobile, distinguish answering a supported prompt from configuring a new session on the host.

## Open the first execution session

Reuse a protected execution conversation that can reach the approved folder. In Orca, follow [the project and agent launch choices](orca-bootstrap.md) before passing the handoff. An already available, supported project conversation outside Orca can perform intake and the approved work it can reach while Orca is pending. If no protected route exists, explain the missing tool or control and guide the least intervention available. Use official sign-in or installs after consent. For WSL or SSH, identify which environment runs the agent and what surface the host actually supports. Have the execution AI verify the path and sign-in. A desktop login does not establish a separate execution-host login. [Codex setup](https://learn.chatgpt.com/docs/cli) · [Claude Code setup](https://code.claude.com/docs/en/quickstart)

Reuse Python 3.8 or newer on the execution host for the setup helpers. On Windows verify an already installed runtime before invoking a launch alias that could install one. If Python is missing and the user approves installation, guide them through the official Python Install Manager or organization-approved installer, then confirm the runtime version in a new project terminal. On macOS and Linux reuse the available supported runtime or the official installer or package source. Keep the handoff and continue independent setup if installation is pending. [Python on Windows](https://docs.python.org/3/using/windows.html) · [Python downloads](https://www.python.org/downloads/)

GitHub is the same service on all routes. Check access from the chosen execution host using the official browser/device flow when needed. Keep credentials on that host. Confirm both Orca sessions resolve the same intended project, test real message exchange and returned work, and check `/goal` in the actual Codex Architect thread. Provider and Orca documentation establish available product routes. Live tests establish whether that combination can complete SYNORA's collaboration, continuation, and recovery checks. If the installed surface lacks a capability, explain the effect and continue what can be done safely. [Orca orchestration](https://orca.dev/docs/cli/orchestration) · [Codex Goal commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

Proceed to [permissions](permissions.md) and the [runtime checks](runtime-pilot.md) for the route you selected. Do not apply example settings before the running tools and the available boundary are understood.
