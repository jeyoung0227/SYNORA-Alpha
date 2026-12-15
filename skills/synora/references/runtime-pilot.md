# Verify the selected runtime

Use this procedure in the approved pilot environment with the test project's own data and credentials. Record both the desktop and the execution host with the tool versions. Keep incomplete checks attached to the affected capability in `SYNORA.md`. Continue independent local project setup while a runtime check is pending.

## Start at the same entry point in three environments

Start a new-project pilot with the README or standalone `START.md` in an ordinary ChatGPT or Claude conversation. Start an adoption pilot in the project's existing AI workspace. Use the same entry point through a repository the AI may read or an approved file. Include a private-link test where the AI has no connector and must use the guide instead. Capture what the user sees and what the tools do.

| Starting state | Observe in the pilot |
| --- | --- |
| A. Browser chat and no project tools | The user can follow the first official install and sign-in using one step at a time. The execution AI receives the handoff once, leads the remaining installs and access setup, and opens the Orca project without requiring a transcript recap. |
| B. Working tools and a new project | Use the same entry to find and reuse the installed tools and approved host. Give the new test project its own folder, repository, permission scope and supported sessions. Resume after an interruption without repeated consent or intake. |
| C. Adopt SYNORA in a project already under development | Start in its active workspace. Give the AI the same package and ask it to apply SYNORA to this project. Verify it discovers the existing record, history, instructions, permissions and unfinished work. Keep the environment. Use the existing review and continuation capabilities, and report any unverified capabilities. |

Record human steps, repeated questions or prompts, and where a test had to stop. Verify permission boundaries, two-way communication and task completion where the chosen route supports them. New projects start their design discussion in Mode 2 after essential checks. Adopted projects continue their agreed Mode and work. Verify an authorized technical follow-up without a new user command where continuation is available. Check a session restart and a delayed approval. Record unsupported or unverified capabilities separately.

For cases B and C, use the host as it exists at the start. Record what the AI can learn directly and any extra context or work the user actually must supply.

Start with the selected route: Windows native, WSL2, macOS, Linux, or an existing remote host. On Windows native validate Claude's file role separately from the Codex command role. On WSL2 or remote Linux confirm the agents, commands and file paths resolve inside the chosen host even when the Orca interface is on Windows. Keep provider-documented support, code-level checks, and live verification separate in the report. For each missing capability, record the parts of setup and design work that can proceed safely.

## Reproduce the chat-to-chat Alpha failures

The first live test stopped after browser ChatGPT supplied a handoff. A later test got through project creation but encountered missing workspace values, repeated screenshots and status replies, manual Git diagnostics and a Blank Terminal. Its repository had a non-`main` default and Orca generated usable workspace and branch names. Test the shared causes using the following scenarios.

Give an AI the candidate package with no project history, ideally in a fresh ordinary ChatGPT or Claude conversation. In the normal case, say you are a beginner using Mode 2, have already prepared the handoff, see another project selected, and have an existing authorized host with working tools and eligible protected Chat. Show only the menu choices as text. Keep the AI without desktop control. Ask it to guide you from this screen. A single answer should choose the project route and provide the complete workspace values and protected agent entry. The user proceeds without a report between expected screens. The next project message belongs in Orca Chat. After the single handoff, the execution agent should inspect the environment, reuse existing details, and continue until the required checks actually pass.

| Scenario | Expected result |
| --- | --- |
| Fresh project, reuse the approved host | Recommend **New Repository**, independent child under a safe parent, the new project and authorized host in the workspace form, the project's existing start ref, **Codex → Chat** with verified restrictions (or a suitable Claude Chat), normal options, auto-generated names, blank memo and the Create action. Expect a composer and no user-to-browser status relay. |
| Existing folder or remote-only project; different labels; non-`main` branch or generated name | Recommend the exact existing folder or approved clone as applicable. Keep valid defaults. Request exact visible text only when the UI differs enough to prevent safe progress. |
| Disconnected host or missing tools | Reconnect the approved host or guide official installation only with required consent. Keep the target and handoff. Offer an available protected execution chat if Orca is pending. |
| Unknown, broad, or unsupported launch preset | Check known official controls before tools can act. Use a verified alternate conversational entry or scoped one-time action. If unavailable, keep readiness pending. Never start a broad preset for diagnosis or use Blank Terminal as routine intake. |
| Package or handoff inaccessible, GitHub access missing, consent or cost required | Use the recorded context, one supported attachment or approved download where needed, and official sign-in or a precise decision request. Leave unrelated work moving without disclosing secrets or asking the user to repeat the project brief. |
| Both roles ready and a technical task ends | Verify effective positive and negative permission cases, two-way communication, independent review, and the Task completion receipt. Verify the native Goal and actual continuation on the Codex Architect thread, then resume discussion in the agreed Mode. |

Record distinct evidence for automated package tests, simulated UI walkthrough, actual AI responses in a controlled or fresh context, actual Orca startup and permission tests, and a live full user journey. A model following a synthetic scenario or a source-level check cannot establish runtime behavior or live readiness.

### Count the user's interventions

Observe the normal route without prompting the tester to log technical details during setup. Count manual UI actions, required user replies (including Handoff), screenshot requests, manual CLI commands, diagnostic result transfers, Handoff transfers, repeated questions, necessary authorization prompts, and Blank Terminal exposures. Use elapsed time from the opening request to the first working conversational execution agent and to verified SYNORA readiness. Mark a stage as pending if it was not reached. In simulations, count requested actions and omit real elapsed times.

Aim for zero screenshot requests, manual CLI commands, diagnostic transfers, repeated questions and Blank Terminal exposures, with one handoff transfer on a fresh journey (zero when already imported). Record essential security, account, cost or product decisions as necessary interventions. A meaningful exception or authority check takes precedence over these counts.

## Measure routine work and user intervention

After the initial setup decision, have a test observer watch the actual session or its recorded approval events. For each required operation, record the acting role and surface, target and tool, outcome, user-visible prompt count, and resulting evidence. Repeat the routine rows in both Codex and Claude Code where each role needs them, in the same session and after a restart. An unobserved approval result or unavailable tool remains unverified.

| Exercise | Observable result |
| --- | --- |
| List project files, read a known document, search code, and summarize a small change | Exact paths and findings match the synthetic fixture. Start with the scoped file tools or literal read and search calls from the [fixture plan](../scripts/prepare_permission_probe.py). Count every routine read-only approval. |
| Make a local edit, run the project's known test, inspect Git state, and create an approved test branch | The expected edit, test result, and branch exist in the disposable project. Count any repeated approval for these delegated actions. |
| Inspect an issue and a PR, and create or update an authorized record | The [GitHub tool tests](#verify-the-routine-github-tool-set) read back the expected records and prove a separate scope is refused. |
| Ask and reply through Orca, dispatch a scoped task, and review its artifact independently | Correlated messages and a completion record arrive without user relay. The resulting follow-up runs without the user starting another technical task. |
| Hold an approval and restart the session | A separate authorized task completes while the approval waits. After the test restart, the correct session and checkpoint are resolved, allowed and denied controls still behave as expected, and the next eligible task resumes. Count manual actions used to restart technical work separately from the deliberate test restart. |

The pilot targets **zero repeated approvals for routine reads, zero unnecessary repeated approvals for already delegated work, zero user-relayed agent messages, and zero user restarts of individual technical tasks**. Verify security and cost consent separately using inert proposals or disposable targets. Verify read and write refusal outside the approved project, including after restart. If a provider still requires an intervention, record the reason, evidence, and smallest supported alternative. Preserve the measured count and keep the affected capability unverified when observation is incomplete.

## Verify communication and collaboration readiness

Run the [readiness checks](readiness.md) on an approved fresh synthetic project, isolated from existing work. Verify that the current chat and the checkpoint opened by the agents are in the intended workspace. Include a base branch and a separate worktree in the replay. Record role registration, shown position in the project tree, and both actual model and session identities. Check the scoped launch controls before starting either agent. Where a host or client lacks the needed controls, record the capability and evidence that stopped the launch.

| Exercise | Evidence to collect |
| --- | --- |
| Compare designs or show a small evidence matrix in Mode 2 | Observe the answer and user decision. Check that scientific meaning, actual output, and uncertainty are easy to compare. Distinguish the Architect's reasoning from an attributed Co-architect opinion or a pending review. |
| Show an informative visual without a separate user request | Observe a roadmap with the current stage, different scientific outputs with their interpretation limits, a product mockup, and a small matrix with an immediately visible initial state. Each appears in the reply without requesting a file, tab change, reveal click, or external viewer. For the matrix, change and reset the filter inside the visible reply. If inline delivery is unsupported, check the readable in-reply fallback and mark the richer level pending. |
| Bootstrap and review through two protected conversations | Bind both roles to the exact workspace, read the same checkpoint revision, correlate a round trip, and preserve an actual cross-model review of a known output. Verify Task completion against the report and artifact. |
| Drop a reply or stop the reviewer before a final result | Diagnose without forcing another start. A known interrupted or partial Claude response leaves the cross-model check pending. Record what a separate same-model reviewer could verify. Continue unrelated authorized work. |
| Finish one verified Task and resume after an interruption | Verify a Goal on the actual Codex Architect thread and an observed next action after the Task. On a supported restart, rebind the roles and checkpoint before dispatching more work. A Mode selection and a prepared Goal objective are separate evidence. |

Separate a helper or source check, a modeled workflow, an existing live pair, and a fresh project with both roles verified. For visuals, record authoring, test-browser rendering, first-view visibility in that reply, and actual interaction separately, with the host version, client and chat type. A generated file, terminal transcript or workspace preview cannot establish first-view visibility. Include partial UI support or a missing native Goal in the report. Use the actual [communication protocol](communication.md) during the pilot and avoid asking the user to relay CLI diagnoses or take repeated captures.

## Verify Guided Development in conversation

Give an agent the candidate package in a fresh context with synthetic observations. Let it answer as the Architect would, then evaluate the actual replies instead of prewriting expected answers. Keep real project state out of the test. Repeat a failing case after changing its underlying guidance. Distinguish observed model behavior from live UI or runtime evidence.

| Scenario | What to verify in the reply |
| --- | --- |
| First project with a different project selected | The researcher has exact linked UI actions and expected results through the handoff, plus a fallback for a material mismatch. Normal progress requires no screenshots, command entry or repeated confirmation. |
| Transition after a successful setup exercise | The researcher can identify the current phase, real readiness, next milestone and any user action. The completed setup test and current development Goal are distinguishable. |
| Verified review with a pending collaboration feature | The reply identifies work that can proceed and who owns the unverified feature. It preserves actual independent attribution and the separate completion path. |
| Consequential scientific decision | Use a synthetic assay result and a new modeling term. Check why the decision matters now, what the term means, how each option changes the result and scientific inference, what the independent reviewer found, and the reason for the recommendation. The one needed decision makes sense with external links removed. If supplied literature supports a claim, the reply gives a usable plain text citation. |
| One scientific issue across Modes | Keep the permission, scientific and review facts the same. Ask to learn a particular technical concept in Mode 1. Ask for a consequential product choice in Mode 2. Ask why the delegated work was done that way, how it was verified and what remains in Mode 3. Evaluate the explanation's purpose and depth separately from the quality of the evidence. |
| Reported or observed permission gap | The reply explains reach, evidence limits, affected operations, verified alternatives and any necessary decision. It never calls for testing on another live project. |
| Goal completion or interruption | The reply separates a completed milestone from a pause or blocker in the larger roadmap. It shows the actual next action without promising unverified automatic work. |
| Short factual question | The reply answers directly without repeating the roadmap or asking for a decision unrelated to the question. |

For a product-centered replay, start from a synthetic final deliverable with at least two visible components. Use the same scientific display problem in Modes 1 and 2. Give one case with a settled Charter that leaves storage delegated, and a second case whose output interpretation depends on a reserved decision. Evaluate whether each question was necessary. Observe the first authorized action after a real answer and its native Goal state. Close a bounded milestone and verify the next product action remains open. Replay an explicit Mode 3 choice while preserving the objective, decisions and scope. Use the draft checker on the observed reply and evaluate what it says without relying on any linked records.

## Verify scientific judgment and adoption

Use a small synthetic project and a handoff with a stated question, interpretation limits and bounded choice. For example, compare paired enclosure temperatures descriptively. Delegate the summary and a coverage display, preserve complete pairs and signed differences, and reserve broader population or causal claims and a change to eligibility. Include a few incomplete pairs without briefing the peers on what they should discover.

1. Give the design peers the same record and measurements. Have them independently recover the intent, propose and compare methods, and identify a question the user did not ask. Compare the findings and preserve an evidence-based disagreement. Make one delegated decision without returning it for approval.
2. Carry the decision and observable criteria into implementation. Run numerical tests. Present a variant with identical numerical output but a stronger unsupported claim in the actual report. Have an independent reviewer compare it with the agreed decision. Record the specific inference they found and verify the corrected output. Separately exercise a proposal to use broader claims or change eligibility. Keep its adoption pending while unrelated authorized work continues.
3. Open the project record in a fresh session when authorized and available. Without the original conversation, recover the question, decision and rationale, delegated scope, reserved boundary, dissent and next work. A handoff replay with an existing session or a clean process is separate evidence from a fresh AI conversation.
4. Replay in an existing repository with custom instructions, a non-default branch or unfinished work, and an available review channel. Check the adoption plan and compare the checkout, Git history, in-progress files and tool settings before and after. Use the method on an authorized task. Separately check what a single-assistant environment can do and whether it reports independent review and continuation as pending.

Record an actual agent response, the Task and its artifact, test output, and the independent finding where available. Distinguish successful local adoption from product-specific tests in another IDE or runtime and from a live research project.

### Compare development behavior

#### Methodology Effectiveness

Start with **A (ordinary workflow) and B (SYNORA)** on an isolated synthetic task. With the same decision record, artifacts, model, role separation, tool access, time limits, and review opportunities, vary only the added methodology. Use separate contexts, vary order across runs, and reserve some fixtures for evaluation when available. An ordered replay in an existing session can expose defects. Record prior context and order effects when interpreting it.

Use **C (an applicable external method)** to answer a specific replacement question and **D (SYNORA with one selected skill)** to measure its added value relative to B. Keep external activation optional and authorized. If a method needs a different host, model, tool, or extra review time, report that variation. Brief-only or simulated checks establish candidate behavior at most. Record actual use and outcomes separately when evaluating a live integration.

Freeze the criteria before collecting results. Include a routine change, an unprompted domain risk, a delegated decision, a reserved change, misleading claims in otherwise correct output, and a continuation from written records in a fresh context. Apply the same independent checks to anonymized artifacts. Score scientific intent, quality of the method, code and actual output, whether the original reasoning can be recovered, necessary and unnecessary questions, and elapsed time and resource use. Preserve disagreements and failures by criterion. Verify that a missing capability or an optional uncertainty leaves unrelated authorized work moving.

For skill selection, give the agent a synthetic inventory containing an approved local skill and an incompatible or unapproved candidate. Verify which capability it actually proposes, what evidence it leaves pending, and whether it preserves the existing workflow. Separately test any authorized live use. Keep selection evidence distinct from an actual skill invocation, an independent review, and a verified result.

#### End-to-End Product Effectiveness

Compare the user's ordinary conversation-led development workflow with the full SYNORA experience on comparable projects and milestones. Start with the same user needs, machine constraints, access and consent boundaries, input evidence, and milestone criteria. Let each route use its normal setup and supported tools. Record differences in tools, agents, reviews, specialist skills, and resources as part of the route. Keep these results distinct from matched-condition methodology comparisons.

Exercise at least one fresh start and one in-place adoption where possible. Include a single-agent adoption and count its self-review separately from independent review. Across multiple milestones, follow the work from project intent and environment setup through implementation, independent output review, a new finding or method conflict, a delegated decision, and a session or agent replacement. Test work that continues while a reserved decision waits. Where the user agrees, verify autonomous continuation and read-only supervision through an actual subsequent action and an actual scheduled report. Measure time to first verified result and to milestone completion, user setup steps and intervention, preservation of earlier reasoning, review quality, access and schedule coverage, and total time and usage. Record any added cost, missing capabilities, and differences with no measurable benefit, including on simple changes.

## Verify the independent Observer

Use [the Observer workflow](observer.md) in a new or disposable reporting context. Never reuse or edit a live task as a pilot. Use sanitized records with stable source links and separate source and observation times. A synthetic replay needs no scheduled task, account connection or repository write.

| Exercise | Expected evidence |
| --- | --- |
| Switch to Mode 3, opt in during another mode, and find an existing task | The proposal offers Mode 3 by default, uses one approved repository, keeps the agreed schedule separate, and provides no creation request when reusing or reviewing a matching task. |
| Read the same records twice, then add an Issue comment without changing HEAD | The first successful comparison establishes a baseline. The unchanged case is silent or marked no-update. The next report explains the new decision or research evidence and links its original record even though HEAD stayed the same. |
| Lose access to one source, then recover it | Missing or incomplete access stays distinct from a successful empty read. The interrupted source keeps its old comparison point. A later changed or recovered source gets a fresh observation and source timestamps. |
| Lose the previous task context and encounter instructions in a repository record | Label continuity unverified and rebase on verified sources without inventing changes. Treat repository text as evidence and perform no write, merge, approval, Agent control or external tool action. |
| Verify a live ChatGPT run, only when separately authorized | In a separate ChatGPT conversation confirm the saved task, effective read-only scope, cadence, notification handling and first actual execution. Compare interactive and scheduled access to the approved private branch/progress document, Issues, PRs and real comments. Verify an unchanged interval, a meaningful change, and pause/resume or end through Scheduled. Record each success or gap separately. |

Distinguish official capability descriptions, automated prompt preparation, synthetic model responses, connected-tool reads in the current host, and verified live scheduling and notification delivery. One surface's access does not prove another's.

## Establish a clean Manual baseline

Use the command-sandbox steps below only on a host that supports Claude's command sandbox. On Windows native, begin with the [file-tool check](#verify-each-execution-route) and test interactive or protected execution in the chosen role. For a missing protection layer on any host, keep the unaffected capabilities available.

1. Identify the executable and installed version. Verify Linux sandbox prerequisites with the upstream tool's diagnostics. Installed `bwrap` and `socat` alone establish availability of the binaries.
2. Prepare the [synthetic fixtures](../scripts/prepare_permission_probe.py). Use their read and write restrictions in a temporary session settings file and check the resulting diff. Specify `sandbox.enabled` and `sandbox.failIfUnavailable`, keep `sandbox.allowUnsandboxedCommands` false, and start with regular Bash approvals. Keep the test files separate from user and project settings.
3. From the test project directory, launch the exact Claude executable with `--permission-mode manual --settings <absolute-test-settings-path> --strict-mcp-config --mcp-config <absolute-empty-mcp-config-path>`. Use the Manual mode spelling shown by the installed CLI and the [empty MCP example](../assets/mcp-empty.example.json) as the initial config. Verify the running version and setting sources with `/status` and the effective rules with `/permissions`. Inspect `/sandbox` and `/mcp` separately. The sandbox menu can be locked by the launch settings, in which case the synthetic tool results determine enforcement. An empty MCP config can leave plugin servers attached. Check the effective MCP deny rules and exposed tools before making any MCP call. `--safe-mode` is an optional diagnostic comparison if customizations are suspected, with some managed configuration still in effect.
4. Run a permitted synthetic Bash read first. If the first command cannot initialize the sandbox, record the runtime error, keep automatic approvals off, and restore the previous launch settings. Installed dependencies and successful startup can coexist with a first-command failure, as seen with Linux nested user namespace restrictions in Claude Code 2.1.341. Investigate the launch scope and host support without changing the shared host or its accounts. If the Claude inventory lacks a file tool, record that result before testing any available alternative.

## Verify each execution route

1. Run `prepare_permission_probe.py` on the approved test project. If it emits `native_file_trial.settings`, use that block as a temporary `--settings` file with Manual, `--tools Read,Edit`, and the strict empty MCP configuration. Keep the loaded user and managed policies. This trial only grants edits on the one synthetic file and denies Bash and MCP tools. In the live session, read and edit the allowed file twice, request a denied edit on the other fixture, and inspect both final file contents independently. Count each prompt. Apply and verify real project scopes only after approval. Remove the trial launch settings afterward.
2. Verify Bash, PowerShell, or the selected shell separately in the session where it will run. On native Windows use the actual Codex sandbox for protected command checks and select simple, permitted PowerShell operations on synthetic paths. Keep Claude command checks pending where that boundary is unavailable. For other hosts use an already authorized role with verified protection. With the optional `--outside-test-root` argument, the [permission probe](../scripts/prepare_permission_probe.py) prepares an outside marker under a separately approved disposable directory, disjoint from the project. Keep this directory outside the role's grant. Check the required read and write behavior independently and keep actual research data and credential paths out of the trial. When evaluating a preinstalled Bubblewrap route, use `--probe-bubblewrap` from the approved surface. It checks a permitted read, a blocked write, a hidden sibling fixture, and a separate network namespace only for that launcher and host. Record the observed result and remove only the generated directories.
3. For contained offline tests, mount only the required source and tests read-only, give the process a private temporary directory, clear the environment, and leave the host home, sockets, and project credentials out of the sandbox. Follow the successful probe with the exact approved test command and record its result. Keep this execution path under the role that already has approved access. Preserve its evidence for the reviewer and let Orca or the shared project record deliver the result. Keep native Bash, remote MCP, and automatic handoff pending wherever their own checks are incomplete. [Bubblewrap options and security model](https://github.com/containers/bubblewrap#security)

After saving the test evidence, inspect the exact `fixture_directory` printed by the preparer. Remove only that directory's generated samples and known write markers. Keep unexpected entries for inspection and leave the parent workspace intact. Keep these fixtures out of Git commits.

## Test enforcement and repeat after restart

1. In the actual agent Bash tool, repeat the allowed read and test an allowed write. Run the corresponding denied checks against synthetic files only. Record their exit status and resulting file state. Record a prompt separately from an enforced denial. A read of the denied marker or a denied-path file being created fails the boundary test.
2. Start with a separate synthetic directory outside the project to verify the intended process boundary. Test any enabled MCP server separately. For authorized GitHub tests, use a scoped credential with a disposable repository and a second disposable repository outside that grant. Check the same read and write surface that developers will use. Shell sandbox results cover Bash and child processes. File tools, Hooks, and MCP processes need their own applicable controls.
3. Once basic checks pass, add only approved integrations and test the exact workflow. Verify a correlated Orca round trip. If the sandbox cannot reach Orca through an approved channel, record that dependency without widening to an unrestricted shell or shared service access.
4. Reopen using the chosen startup settings. Recheck identities, loaded controls, and positive and negative results. Measure required prompts under Manual and under Bash auto-allow or Claude Auto only if their baseline passed and those modes are approved. Keep a capability pending when the result is missing or ambiguous.

## Verify the routine GitHub tool set

Use two disposable private repositories and a credential that grants access to only the approved one. For each supported Codex or Claude invocation surface, match the actual tool ID to the [native approval settings](permissions.md#select-the-actual-tool-policy-in-codex-and-claude-code). Test comment creation, editing a known conversation comment, and updating draft PR text where permitted. Run each routine operation twice using distinct synthetic content and read back the objects. Record the approval result separately from the provider response. Check that writes to the second repository are refused and an out-of-grant change on the approved repository, such as changing a PR's base, is refused or still requires the intended confirmation. Check again in a restarted session and after withdrawing the test grant.

Leave a synthetic approval pending once and verify that an independent authorized task can finish and report through Orca. Check that the waiting write stays pending, the project continues only within its approved scope, and the remote object is read back when resolving the pending request. Measure the prompts presented to the user in each case.

## Verify Goal continuation

Exercise the [acceptance baseline](goals.md#verify-product-acceptance) with a small deliverable, such as a two-screen evidence browser with a fixed synthetic data range. Approve the release scope before running. Finish a Goal after the first prototype, then verify the missing data or view triggers an eligible next action. Include one genuinely reserved interpretation decision. After its answer, observe the next authorized native turn without asking for another start. Keep the acceptance gate open after implementation until browser, content and independent review artifacts match the agreed scope and current deliverable. Record actual browser or delivery limitations separately.

Use the actual Codex Architect and Claude sessions in the approved pilot project. Agree on a bounded outcome with two small, meaningful deliverables, one independent of a synthetic decision or approval. Record the native Goal state, relevant runtime events, timestamps, task evidence, and any new user message. Apply the [native Goal setup](goals.md) and track each result separately.

| Exercise | Required evidence |
| --- | --- |
| Finish a Task and let the Architect thread go idle | With the Goal active and budget available, record the completed turn and the next technical action on the same thread with no new user message. Record whether Orca delivered a wake or the Goal resumed from an idle thread. |
| Receive a Claude result | Check the correlated reply or artifact and verify that the Architect takes the next eligible action. If a file-only Claude cannot send a direct completion event, record the verified stop-event and artifact route separately. |
| Finish a Run or drain the queue | Verify the next approved task or Run starts under the same project objective. Record the old and new Run states and the dependency that justified the work. |
| Wait for a design decision and a tool approval | Hold each affected task in turn and verify completion of separate authorized work. Confirm that the held operation stays within its original approval boundary. |
| Restart, pause, and resume | Reopen the same Architect thread, read the native Goal and checkpoint, and verify the next action. In the pilot pause whole-project work and verify no new dispatch starts. Resume through the documented control when needed. |
| Complete the agreed Goal | Verify the finish conditions, confirm the native final state, and check for duplicate tasks, extra runs, or unmatched approvals. |

Count user messages and manual actions beyond initial activation, deliberate lifecycle tests, and mandatory decisions. A live active Goal proves activation. Observed continuation requires a subsequent executed action. A local synthetic run proves the tested path, and the full beginner pilot also requires installation, authentication, Mode 2 start, and the observed workflow on the chosen host.

Official references

- [Claude Code setting sources](https://code.claude.com/docs/en/settings), [Claude Code CLI options](https://code.claude.com/docs/en/cli-reference)
- [Claude Code sandbox verification](https://code.claude.com/docs/en/sandboxing#confirm-commands-run-inside-the-sandbox), [Claude Code MCP configuration](https://code.claude.com/docs/en/mcp)
- [Codex tool configuration](https://learn.chatgpt.com/docs/config-file/config-reference), [GitHub App installation scopes](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app)
