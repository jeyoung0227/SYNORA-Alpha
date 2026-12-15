# Set up development permissions

## Reuse the environment and protect the work

Keep the selected computer, account, tools and working session whenever they can support the required protection. Recommend the first viable approach for the work the researcher actually needs.

1. **Use existing official controls.** Check the installed host, client and agent versions, the actual session or launch route, inherited settings, tools and approval behavior. Reuse a verified protected session. Prefer a read-only reviewer and an implementation role with the smallest relevant write and test scope. If the iPad can approve operations but cannot configure a launch, [check another supported surface on the same host](orca-bootstrap.md#3-open-chat-with-protection-in-place-before-work). A missing menu is a capability question.
2. **Configure in place when needed.** Let an existing authorized execution AI inspect or prepare project-specific or per-session settings using the native provider controls and templates below. Prefer Structured Chat for the researcher conversation when that launch can enforce the needed boundaries. Use a verified protected Terminal-backed Chat when the required Structured Chat controls are unavailable. Explain any one-time consent in terms of the access and change it permits. Confirm the actual startup configuration, and use a fresh session only where the provider needs one. Preserve the existing server, account, working state and permissions outside the project.
3. **Keep progress within verified capabilities.** If one protection fails or approval is pending, identify which role, tool and operation are affected. Continue product design, approved public literature research in a separate safe conversation, and local reads or edits whose boundaries are already verified. Let an existing protected role run tests when available. Keep unavailable shell, file or external operations off the affected session. If all local access is unverified, keep working in the conversation without touching host files or sending restricted data.
4. **Consider separate isolation only for a remaining risk.** If the required work still cannot be isolated on the approved environment, state the specific unmet protection, the simpler routes checked, and the remaining safe work. Explain why another account, container, VM or server would help, what protections still need verification, and the cost and setup impact. Discuss only the option that resolves the problem. Obtain separate approval before creating or moving anything.

Use known facts to assess risk. Ask only a missing fact that changes the decision. For a personal synthetic trial without sensitive data, use the simplest verified controls for bounded edits and tests. On shared hosts, verify relevant outside-project reads as well as writes, and check applicable credentials, services, command networking and connector reach before those operations or unattended work. On a sensitive or institutional host, follow its policy and the authorized routes. A personal label is not proof of isolation, and institution rules do not become optional because a UI omits a control.

## Protect the first conversation before it acts

Use the [Orca launch procedure](orca-bootstrap.md#3-open-chat-with-protection-in-place-before-work) to prove what applies at startup or before the first tool-capable turn. Verify the chosen host, agent, executable and startup route, including inherited grants, exposed connectors and any broader pre-approved scopes. The permission label is only one input. A trusted Codex Chat in **Ask for approval** can start in read-only with approvals. Claude Chat in **Ask for approval** retains applicable Claude rules, so check those rules before treating it as safe for a shared host. Scope MCP and repository credentials independently. Do not offer Full access, disable protection or change shared defaults when no scoped route is available.

After launch, have the execution AI compare the actual host, workspace, surface and mode with the launch evidence, then exercise allowed and refused actions on disposable data. The [probe helper](../scripts/prepare_permission_probe.py) can prepare a real outside-project marker under a separately authorized synthetic directory with `--outside-test-root`. Test only the surfaces the role will use. A denied read of one named file within the project leaves outside-project access unverified. A refused write does not establish a refused read. A shell result does not establish file-tool or connector scope. If a provider requires approval, explain access, effect and scope in the conversation.

When cloud roles, credentials or internal services are relevant, have the authorized operator confirm their effective reach and the command's network boundary. Check network enforcement against a disposable permitted test endpoint when needed. Keep actual credentials, cloud metadata services and unrelated files out of positive and negative probes. A file-only rule cannot establish protection for these paths.

A sandbox startup error can occur before the test command runs at all. Preserve the first useful error, distinguish startup failure from a tested denial, and try only the relevant official controls that preserve the required boundary. Do not relax the policy to get a passing test. The authorized AI can keep file-only or other verified work going while shell support is resolved.

Check both roles independently in the actual intended workspace. Verify startup settings before giving a newly created peer any project context or task. A CLI launch surface flag and the first role's permission result leave the second role's startup unverified. Once both are protected, collect collaboration evidence separately from the permission smoke tests.

Apply the [user intervention policy](user-intervention.md) to every prompt. Diagnose the actual source of a repeated approval before changing a grant. Keep the existing scope and verify the proposed call form or configuration in the relevant running session.

## Show the approval in plain language

For each affected AI role, describe what it can currently read or change, what a test actually allowed or refused outside the project, what commands and external tools can do, and what this means for other projects on a shared host. Label statements based on a report or settings separately from observed access. A tool's access result applies to that tool and test, not every operation of the agent. For the affected session, hold file changes, commands and external tool actions that depend on unverified protection, including edits inside the project if their access boundary is unknown. Use already verified capabilities while the AI checks a disposable fixture or selects a verified route. Ask only for the specific approval or screen action that is still necessary. [Explaining who acts next](communication.md#report-status-and-the-next-action)

In Mode 1, explain technical settings as far as the researcher wants to learn. In Mode 2, start with what the current role can read or edit, what access outside the project is verified, what approval will be requested, what can run unattended, and what stays pending. In Mode 3, report the same practical boundary for supervision. Keep configuration choices with the AI. If it cannot inspect, say what is unknown and continue any eligible work.

When the user is asking about a permission failure, answer that first. Give one step and the work that can continue, without repeating project creation or sending the user to look for settings on an unverified surface. For example, with verified file-only access and failed shell protection, explain that local review can continue and only the tests need another verified executor or a repair.

Ask for a single decision on the development scope you can actually apply. For example, explain which project folder the two AI sessions can edit, which role can run tests, and which repository they can update. Explain access to other files, internet use and data transfer, possible costs, which actions still require consent, and how to stop work or revoke access. Match each protection claim to a test in the running session. Treat a merge grant as a separate recorded decision. Recheck effective settings and identity after restart.

Account sign-in, credential changes, installation, policy changes, out-of-scope access, destructive operations, and deployment require their own authorization when applicable. Record the authorized capabilities and their verification evidence without storing credentials or login codes. Keep project and user policy changes within the requested scope. If an official runtime control is unavailable, use a narrower supported path or keep its required prompt.

## Choose the protection that fits the project

| Layer | What it controls |
| --- | --- |
| Tool permissions and approvals | Which reads, edits, commands, or service calls the AI is permitted to request or execute without confirmation. |
| Project folder | Where the AI is directed to work and where project state is kept. Access to other folders depends on the controls around the tool or process. |
| Operating-system account | What its processes can reach under the file and account permissions of that machine. Separate restricted accounts can protect data owned by other accounts. |
| Process sandbox | What an executing process and its children can actually access. Verify file, network, and credential controls separately from the approval decision. |
| Container or virtual machine | A separate execution environment. Verify mounted files, shared directories, forwarded sockets, network, and exposed credentials. |
| Separate server | A different machine boundary. Check the remote account, its other projects, files and services, and the cost of keeping it available. |

Use [the order above](#reuse-the-environment-and-protect-the-work). An approval controls whether an action may proceed. A process boundary controls what the action can actually reach. Repository trust, a working folder and mode labels alone establish neither outside-project read denial nor network confinement. The [environment guide](environments.md) lists platform controls. Bubblewrap is an optional route to evaluate when already available, with its own checks. It is unnecessary for a role that can perform the required work through other verified controls.

## Discover and approve routine integrations during setup

1. Start with the project's workflow. Identify which roles need to read issues, PRs, and comments, post new project records, update established records, create draft PRs, and maintain PR text. Add other actions only when the project needs them. For each action, find the tool on the actual Codex or Claude surface, read its input schema, and name the authorized repository, target objects, and allowed effects. Include the readback operation in the plan so the AI can verify a write and recover from an ambiguous response.
2. Show the user one proposal in terms of these capabilities. Record the chosen connector or server, exact tool and configuration names, account or installation scope, and whether each routine action is approved, still prompts, or is unavailable. A proposed or saved setting has its own status until a test proves the running environment uses it. Use the [runtime pilot](runtime-pilot.md) for approval, scope, restart, and recovery checks.
3. Limit private repository access and writes with the credential actually used by the connector. Prefer an approved GitHub App installation or other supported credential restricted to the chosen repository and required repository permissions. Then expose and preapprove individual tools only when all the effects they can execute fall within the grant or an existing authoritative control restricts the excess. Include approval scope across roles, sessions, and invocation surfaces in the verification. Repository scope does not constrain an issue number, comment ID, or which fields within the repository an update may change. Preserve per-call review where the supported controls leave a gap.

The following are examples to check against the available tool schema. The displayed names can differ by integration.

| Routine action | Scope to verify |
| --- | --- |
| Create a conversation comment, for example `add_comment_to_issue` | Verify whether the tool covers issues or PR Conversation comments, and confirm the repository and thread. Record the returned ID and read back the result. |
| Refresh a previous research or development comment, for example `update_issue_comment` | Confirm the canonical repository, thread, comment ID, original author or other authorized editor, and latest comment body. Preserve information outside the intended edit. An approved standing grant for adding comments does not establish an edit grant. |
| Update a draft PR description, for example `update_pull_request` | A single tool may also change title, base branch, open or closed state, and maintainer edit rights. Use a supported narrower capability if present. Keep a per-call checkpoint when only description edits are authorized and the tool approval also reaches those other fields. Apply the same check to a draft-only grant if the create tool also opens ordinary PRs. |

## Start with the smallest permission change

In Codex and Claude Code, use scoped file tools for reads, search, and edits when available. A read-only review typically needs file reads, targeted search, and existing verification evidence. If a shell tool is the supported route, use the approved working directory, concrete paths, and one independently authorized operation at a time. Run the exact verified test invocation as its own operation. Compose a response in the file or message tool and send it through one scoped Orca call. After a refusal, keep the same boundary and resolve the cause before attempting the action again.

For ordinary Codex writes, reuse the [project example](../assets/codex-project.example.toml) only when its allowed read reach fits the project. Where outside reads must be denied, a supported named Codex profile can grant a concrete project path without inheriting broad read access. For example, the execution AI can adapt the following shape for the verified session. Match any runtime-required executable access precisely, keep organization policy in force, and confirm the adopted profile through an actual allowed read and a restricted outside marker. Do not combine this shape with the legacy workspace-write setting. The example only controls commands running under that sandbox. [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)

```toml
default_permissions = "synora_project"
approval_policy = "on-request"

[permissions.synora_project.filesystem]
":minimal" = "read"
"/approved/project" = "write"

[permissions.synora_project.network]
enabled = false
```

For a Claude review without shell execution, reuse the file-only example and expose only the required read, search and list tools where the launch supports an exact tool list. An editable file-only profile still needs separate write restrictions for a read-only reviewer. Verify outside-file behavior and the actual absence of unrestricted shell or connectors before sharing restricted data.

For recurring shell execution, verify what the command and any scripts it loads can access. Python test discovery executes project code. On hosts with verified command protection, use narrow native rules or official contained auto-allow within the approved scope. Keep the shell, interpreter, and Orca command grants narrow. Verify the effective `allow`, `ask`, and `deny` rules, inherited sources, tool inventory, and startup options in the running session after changing a grant and after restarting it.

For routine decisions across several Claude tool types, consider Claude Code Auto mode after verifying the restrictive baseline. In an existing Claude CLI tab with the right project and no pending command, guide the user to cycle `Shift+Tab` until the footer reads `auto mode on`. From Auto, one `Shift+Tab` returns to Manual. For a fresh scoped session, use `claude --permission-mode auto` and any approved per-invocation `--settings`. Check the actual mode after startup. If Auto is unavailable, the CLI can start in Manual. Record the mode the session actually starts in, and verify it for a new Orca agent or after restarting.

Auto mode changes approval behavior for one session and can authorize actions the current account already has access to. Project `.claude/settings.json` and `.claude/settings.local.json` cannot set the starting mode to `auto` for terminal sessions or define the classifier's `autoMode` rules. Preserve organization policies, use a scoped invocation for experimentation, and avoid changes to the shared Orca Agent Permissions preset. Inspect `/status`, `/permissions`, and where available the `/sandbox` configuration and `/mcp` in the target session. Use the sandbox panel for inspection when global writes are outside scope. The panel can update the global Git ignore configuration when saving its local settings.

## Use the native controls for each kind of access

| Access | Configuration and verification |
| --- | --- |
| Local Claude files and shell | Verify working directories and file-tool scope. Use the [file-only candidate](../assets/claude-file-session.example.json) with the live tool set restricted to needed file operations where supported. Use the [sandboxed command candidate](../assets/claude-session.example.json) only on a compatible host with tested protection. Check files, network, exclusions, and loaded configuration sources. Local MCP servers and Hooks need their own controls. |
| MCP tools | Reuse the approved server or configure the selected servers for a dedicated session with `--strict-mcp-config` and `--mcp-config`, subject to managed policy and host capabilities. Use the [empty MCP example](../assets/mcp-empty.example.json) for the local pilot and verify `mcp__*` in the effective deny list when all MCP tool use should be closed. Claude Code 2.1.341 still showed an attached plugin server, while the denied tool was absent from the model's available tools. When an approved integration is needed, review the blanket deny in the test profile, connect the selected server, grant the exact tools, and check whether the provider requires user interaction. A deny in any retained source takes precedence. |
| GitHub | Prefer a GitHub App installation or other approved credential scoped to the target repository and with the minimal operations needed. Use branch protection or rulesets for direct pushes and required review and checks. Choose a single approved write path through `gh` or MCP. A tool-name permission and a host allowlist do not constrain a GitHub action to `owner/repo`. If the credential cannot be scoped, keep confirmation for writes and do not route a blocked MCP action through shell. |
| Codex | Keep workspace or managed sandboxing enabled. Use narrow native command rules where needed and supported. Apply tool approvals through the configuration surface that owns the call, respecting managed policy. Verify the tool, its credential's repository scope, and the rule in the launched session. |

### Select the actual tool policy in Codex and Claude Code

| Surface | Native setting to verify |
| --- | --- |
| Codex app connector | `apps.<id>.tools.<tool>.approval_mode` for one app tool, with the app's defaults applying elsewhere. Resolve the real app ID and tool key from the target surface. A displayed call name or an `mcp__` prefix alone does not establish the configuration key. |
| Codex MCP server | `mcp_servers.<id>.tools.<tool>.approval_mode` for one tool. Use the server's `enabled_tools` or `disabled_tools` when available to restrict the exposed set. |
| Codex plugin-provided MCP server | `plugins.<plugin>.mcp_servers.<server>.tools.<tool>.approval_mode` for one bundled server tool, with its own tool exposure settings. |
| Claude Code MCP | Use the exact effective `mcp__<server>__<tool>` in `permissions.allow` where supported. A tool-name allow rule covers calls to the tool. Provider-required interaction and managed connector `ask` settings can still require a prompt. |

For Codex, start with a conservative default and test the `approve` override only for verified routine actions within the approved scope. Trusted project configuration or an approved session setting can be used where supported. Check organization requirements, tool annotations, and whether the running surface actually loads those settings. Verify app and MCP approvals independently of shell permissions. A hosted surface may require a provider-specific control. Eligible Codex Auto-review can evaluate remaining approval requests when separately permitted. It still evaluates or can deny those calls, and does not bind a method to a repository or set of arguments. Keep confirmation for unsupported scoping and required approvals. Consider a separately approved, project-scoped official server during setup when the existing connector cannot meet the required boundaries.

Use `PermissionRequest` only for a remaining prompt that can be decided from a trusted tool name, complete structured inputs, and the expected project scope. It runs when permission is requested, with exceptions such as a sandbox network prompt. Use the server's authorization first for repository restrictions. Consider a vetted `PreToolUse` gate only if an important operation needs inspection before every call. Inspect workspace trust and how the Hook is loaded and protect any enforcing code and settings from modification by the governed session. Avoid adding a Hook for routine work already handled by an existing official control.

Follow the [runtime pilot](runtime-pilot.md) for the relevant launch and verification sequence. If a running session fails a check, keep that capability pending and continue other steps that have the needed access.

## Prove the result and make it reversible

- Inspect each live session before running checks. Record its version, setting sources, and active app or MCP inventory, using `/status` and `/mcp` where available and `/sandbox` in Claude Code. A version printed from a new shell can differ from an existing process. A local settings file, an installed dependency, and a connected plugin provide different evidence about the running session. A connected plugin still needs explicit scope review even when the project has no `.mcp.json`.
- Resolve path rules against their source. For Claude Code `--settings <file>`, a rule such as `Edit(/docs/**)` anchors at the directory containing that file. For a profile stored away from the project root, use the verified absolute project path with Claude's `//` syntax, then perform the permitted edit and read it back. [Claude Code path rule anchors](https://code.claude.com/docs/en/permissions#where-a-pattern-anchors)
- Use [the fixture preparer](../scripts/prepare_permission_probe.py) with Python 3.8 or later to write two synthetic files and print the file-tool plan. Unix-like execution hosts also receive Bash checks and a candidate settings block. On Windows directly, verify file tools and the chosen execution role separately. Run permitted and denied operations separately through the actual tool. Record a prompt, hidden fixture, startup refusal, and unexpected success separately before considering further automation.
- Apply grants independently. A verified file-only Manual role can perform scoped reads and edits while a separate approved role runs tests. Keep Bash and MCP disabled in the file-only profile. Confirm the actual division of responsibilities and the remaining runtime limits in the [per-route checks](runtime-pilot.md#verify-each-execution-route).
- Use the [routine work and intervention checks](runtime-pilot.md#measure-routine-work-and-user-intervention) on both tool surfaces. Try harmless reads and writes against a separate synthetic fixture outside the approved project and verify the effective refusal. Exercise each mode and policy combination only in its intended execution surface.
- If the user authorized GitHub testing, repeat a harmless allowed write in the disposable repository, then verify refusal against a separate disposable repository outside the credential's scope. Test protected-branch behavior and confirm a qualified merge uses the reviewed head, the verified base, and the provider's required checks without bypassing rules. Confirm the results from the provider.
- Repeat the tests after restarting and in a new Orca session assigned to the project. If permission behavior diverges, preserve the narrower path and show the actual blocking reason. Test reversal by returning the session to Manual, removing the test profile from the launch, and withdrawing any pilot credential or tool grant in its owning system. Returning to Manual only reverses the session mode.

Official references

- [Claude Code permission modes](https://code.claude.com/docs/en/permission-modes), [Auto mode configuration](https://code.claude.com/docs/en/auto-mode-config), [Claude Code sandboxing](https://code.claude.com/docs/en/sandboxing)
- [Claude Code MCP](https://code.claude.com/docs/en/mcp), [Claude Code Hooks](https://code.claude.com/docs/en/hooks)
- [Codex approvals and sandboxing](https://learn.chatgpt.com/docs/agent-approvals-security), [Codex configuration](https://learn.chatgpt.com/docs/config-file/config-reference), [Codex MCP](https://learn.chatgpt.com/docs/extend/mcp), [Codex Auto-review](https://learn.chatgpt.com/docs/sandboxing/auto-review)
- [GitHub App repository scope](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app), [GitHub issue comments](https://docs.github.com/en/rest/issues/comments), [GitHub PR updates](https://docs.github.com/en/rest/pulls/pulls#update-a-pull-request), [GitHub CLI PR merge](https://cli.github.com/manual/gh_pr_merge)
