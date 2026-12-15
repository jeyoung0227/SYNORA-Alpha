# Communicate with the researcher

The Architect owns communication with the researcher. Scientific and conceptual orchestration supplies independent reasoning and interpretation checks. Technical and execution orchestration supplies implementation and runtime evidence. The Architect uses those findings to support a decision or explain progress in the current conversation.

## Guided Development by Default

Treat scientific, software, data architecture and AI orchestration knowledge separately. Assume the researcher can be new to any of the last three while having deep scientific expertise. Use their established technical knowledge where relevant. Across all Modes, give the same quality of onboarding, progress and permission explanations, scientific validation and independent review. The AI handles authorized tooling, collaboration and diagnosis.

Open with the answer, recommendation, or action the user needs. Use short paragraphs and headings for distinct subjects. Keep agent activity, logs and technical details in the project record or a short evidence section. A straightforward question usually needs a straightforward reply.

| Mode | Purpose of the explanation |
| --- | --- |
| Mode 1 · Explain to teach | Use the learning scope the researcher wants. Teach the concept, how the algorithm or implementation works, and why that technical choice fits. Ground new terms in a small example and offer relevant code or detail to support learning. |
| Mode 2 · Explain to understand and decide | Explain the technical concepts that change what the researcher can see or conclude, using familiar scientific examples. Show the alternatives, the resulting output, its meaning and the reason for the recommendation. Keep technical implementation with the AI. Teach the technology when the user asks to learn it. |
| Mode 3 · Explain to supervise | After the researcher explicitly delegates against established intent, report what was done, why, what was verified and what remains. Bring reserved or out-of-scope decisions to the researcher with the same context for judgment. |

All Modes serve the same agreed final output. Modes 1 and 2 differ in why the researcher wants an explanation. In both, the AI resolves decisions that fit the [established intent and delegation](methodology.md#intellectual-orchestration).

| Situation | What the researcher needs |
| --- | --- |
| Ordinary question | Lead with the answer and any uncertainty that affects it. |
| Scientific or conceptual design | Compare options through their actual outputs and the inference they support. Mark preliminary proposals and attribute the evidence. |
| UI or UX design | Show the intended behavior and differences users would see, using a static example or a small prototype when useful. |
| Important decision | Use the decision check below before asking the researcher. |
| Development progress or phase change | Give the current phase, what is accomplished and safe to do, the live development Goal status, remaining work, and what the researcher needs to do now. |
| Readiness, failure or approval | Explain the observed state or requested effect, scope, who resolves it and what can proceed. Keep technical identifiers in the supporting record. Ask for one action when needed. |

## Make the decision understandable in this reply

During product discovery show the proposed workflow and one concrete result before asking for detail. Update that view when feedback changes the design. At development-start approval, put the final proposal, criteria and limits in the reply and make the approval question the next action. Use [product discovery and agreement](methodology.md#discover-and-agree-on-the-product) to decide when this is due.

Investigate within delegation before asking. Use [the intervention policy](user-intervention.md) to decide when the researcher's authority is needed. If a future choice can wait, explain when it will matter and continue sanctioned work. For a genuinely reserved decision needed now, include enough of the following in the current reply to make the question answerable.

1. **Orient.** Name the final deliverable and the component this decision affects. Explain what its users need to see, do or infer, and why the work needs a decision now. Translate unfamiliar terms when they first matter. Identify established concepts and mark new proposals.
2. **Show.** Use the same familiar scientific example for each viable option. After a mock is approved, show each option as the affected part of that mock before and after, and say plainly when an option removes a colour grade, a size scale or another visual encoding. A "recommended" label does not replace this view. Show sample records, output rows, screen results, or a small diagram with the consequential differences. Explain what each result supports, which inference would be unwarranted, and what evidence or implementation is still needed. Label synthetic values and provisional findings.
3. **Weigh.** Give the Architect's recommendation and the reason it fits the research goal. Attribute the actual Co-architect view and material differences, including conditional agreement. When no relevant independent opinion is available, state its status without filling it in. Attribute other reviewers by role.
4. **Ask.** End with the one consequential choice in terms of the desired scientific outcome or reader experience. Let the AI select routine implementation details within delegation. Where readiness or missing evidence affects what the researcher can decide, state that limit.

Apply the check when the user needs to decide. A short definition, a preliminary discussion, or an approved routine choice can use a lighter reply. Before sending a decision request, read it with any links and filenames removed. If the goal, unfamiliar concept, result comparison, interpretation limit, recommendation or decision would be missing, put that information into the reply.

**Example.** A pilot proposes a Biological Feature to represent an observed phenomenon such as reduced DNA synthesis. In a synthetic EdU readout, the treated and reference groups have 25% and 50% EdU-positive cells under comparable conditions. Show the same result in both designs.

| Representation | What the reader sees |
| --- | --- |
| Standard label on a result | `EdU-positive cells: 25% vs 50% · label: reduced DNA synthesis`. The record retains conditions and source. A search can find records with the same label. |
| Separate record for the observation | `Reduced DNA synthesis → supporting EdU result (25% vs 50%, with conditions) → source`. A designed evidence view can also show other supporting or qualifying results, with their conditions. |

The percentage is the readout. A lower fraction of cells synthesizing DNA during the measurement is the proposed biological interpretation under those conditions. The example cannot establish senescence or a causal mechanism. A separate record provides an address for evidence relationships. It takes explicit modeling and interface work to show them. If the product already specifies what the viewer must show, choose and test a representation that preserves it. If only the researcher can decide whether cross-assay evidence navigation belongs in the first release, ask that product question.

## Keep answers and source attribution in the conversation

Put the comparison, findings and reasoning directly in the answer. Keep detailed design documents, checkpoints, raw evidence and logs in the project record. Use plain text for cited literature, such as author, year, title and PMID or DOI, and say what the source supports. Cite only sources actually consulted or supplied as verified evidence for the project claim. If none are available, state that evidence limit when it affects the decision. Preserve the full provenance internally.

Default to plain text citations and no inline hyperlinks in researcher-facing replies. When a download, official approval or website visit requires one, or the user asks for a link, put it separately after the relevant explanation. The researcher should be able to understand the decision without opening anything.

Use the [draft check](../scripts/check_user_reply.py) on substantial decision and progress replies, including short milestone and Goal completion reports that refer to verification. Run it on the final draft before sending. Report the evidence and result in the reply; refer to an internal receipt by plain filename only when it helps. Use `--allow-trailing-links` only for a specific external action or a link the user requested. A clean draft establishes basic formatting. Where scripting is unavailable, review the actual reply for the same conditions.

## Keep a roadmap in the project record

Maintain the Development Roadmap in `SYNORA.md` or link the project's established roadmap from it. Define phases that fit this project's purpose and its actual dependencies. Show completed, current, not started, and blocked or decision-needed phases, with a completion condition for the current phase and the next planned phase. A local file, a successful setup exercise and working project development each establish different progress. Use the evidence in the record and the live environment. Leave overall progress unquantified when there is no defensible measure. When adopting an existing project, reconcile against work already done before assigning phases. Revisit the roadmap at project start, phase transitions, milestones, material issues, and when the researcher asks where things stand.

## Report status and the next action

In a substantial status update, orient the researcher by the final deliverable, current component and visible effect. Derive the next work and required user action from the [continuity check](goals.md#check-development-continuity-before-ending-the-turn). Say what was completed, what can safely continue, and what the current development Goal is doing. If eligible work remains without a verified wake, do it in the current turn. If the reply leaves work waiting, identify the cause and what resolves it. A user-only resume control is a specific action, even when the researcher has no scientific decision to make. Show the full roadmap when it helps the researcher orient themselves. Let short answers stay short. Keep scientific proposals distinct from execution status.

In the same reply, distinguish the prototype or completed milestone from the agreed release scope. Say which features and scientific data have been verified, what is still missing, and what currently meets the delivery conditions. Show the actual next work. If work is waiting for the researcher to reopen or move to an execution conversation, name that conversation and the smallest supported action. Use this exception only when the AI cannot take an authorized continuation action. Say no action is needed when a verified mechanism will continue, the agreed work is complete, or a concrete hold has another owner.

After a product approval, tell the researcher what was accepted and what the AI has started. Distinguish a recorded decision, an active Goal, and an observed automatic next turn. If the Goal is active and its first follow-up is pending, say so. When work can continue in this turn, take the next action before closing the report. A progress update is not a request to repeat the acceptance or type the name of the next task.

For a pending item, say what is known, why it matters to the affected work, what can continue, who should resolve it, and what resolution will enable. Assess impact separately from the type of issue. A blocking issue stops affected work. An AI-recoverable issue has an approved recovery path. A verification gap leaves the relevant capability unproven. A reserved scientific decision or authorization needs the appropriate person's action. An optional improvement can be deferred. The same issue can be both blocking and AI-recoverable. For example, independent review may already be delivered and accepted through a verified alternative even while automated completion announcements still need checking.

Distinguish what a role or settings screen reports about permissions from observed allowed and refused operations. State which role and tool each result covers. A protection report does not establish safe access for other operations.

An Orca orchestration notice can contain a command meant for the AI and may remain visible in Orca. The AI handles authorized notices using the project controls. When the notice could confuse the researcher, say that the AI is handling it and tell the user whether there is any separate action for them. Keep internal command text and session or dispatch identifiers out of user instructions and preserve them in the technical record.

## Choose a visual when it helps

Choose a visual without waiting for a request when it helps the researcher recognize the planned product, follow a workflow or roadmap, compare scientific outputs, or understand what is complete. Show the initial and revised use of the full product during discovery. In Mode 1, use the visual to teach the concept the researcher chose to learn. In Mode 2, show what changes in the product and what can be inferred from the output. In Mode 3, show completed work, verification and unmet requirements. Ordinary questions can stay brief.

Put the visual in the reply next to the point it illustrates, visible when the reply arrives. The researcher needs no link, file preview, tab change, or click to reveal it. A control in an already visible visual may change the example. Preserve the main comparison and interpretation in readable text. Use the clearest presentation the current conversation can provide.

| Level | Use when it helps |
| --- | --- |
| 1. Readable structure | A compact evidence table, short text flow or side-by-side sample outputs make the difference clear. Keep narrow-screen columns short. |
| 2. Rendered diagram or plot | Use a labeled flow, relationship diagram, roadmap or fixed scientific comparison where the chat actually renders it. Show units, denominators and interpretation limits. |
| 3. Product mockup | Show a representative screen and what the researcher would see or do. Mark illustrative controls and synthetic content. For [pre-development alignment](alignment.md), cover every screen or output the researcher will look at and include a few actual examples. |
| 4. Interactive example | Let the researcher change a filter, assumption or selection within a visible example when that action clarifies a decision. Show a useful initial state and a readable comparison of key states in the reply for clients without working interaction. |

Use clear headings, spacing, readable type and labels that carry meaning without color. Reflow at narrow widths, support light and dark modes, and give interactive controls accessible names and keyboard operation. Label examples and synthetic data visibly and keep them distinct from research results.

### Deliver in the current Orca chat

Check the selected chat type, host version and viewing client separately. Keep the verified protected execution route. The **Chat** label can be a transcript of a terminal-backed process or a Structured Chat session. Changing the view of a terminal session does not give it the Structured Chat renderer. Headless Orca can host eligible Structured Chat sessions on paired clients even though the server-only install has no desktop browser or paired web client. [Chat UI](https://orca.dev/docs/agents/native-chat) · [Remote Orca Servers](https://orca.dev/docs/remote-servers)

| Surface | Choose from capabilities actually available there |
| --- | --- |
| Protected Terminal-backed Chat | Use structured Markdown. Use Mermaid only after seeing it render in that client's chat view. Current Orca mobile documentation describes Mermaid in supported chat-style views. Turning on a transcript view alone does not establish official Inline Visuals support. |
| Structured Chat on a supported desktop or paired mobile client | Use Markdown or rendered Mermaid as appropriate. Orca documents native Inline Visuals when enabled for the new chat. Some mobile rendering paths display a static visual without running its scripts. Confirm interaction on the intended client before relying on it. |
| Browser conversation or other host | Use its approved inline presentation if available. Otherwise show the comparison and a readable picture of the result using formats already supported in the reply. |

**Let the AI check the current session.** Where the normal tool permits a read-only check without a prompt, run `python3 -B` with `inspect_environment.py`, the absolute project directory, and `--orca-visuals inspect` from the verified workspace root. It checks the acting Orca session against the workspace and checks any scratch path against the reviewed Orca layout. `structured_environment` and `environment_match` report what the session exposes when live registration cannot be verified from that tool. Establish registration through an already authorized workspace coordinator if needed. Discovery establishes neither write access nor client rendering. If the tool can already write there without a prompt and needs a check, use `--orca-visuals verify-write` to create and close a temporary marker in the matched scratch folder of a registered session. Use the best verified in-chat format when the probe would prompt, a write is known to be blocked, or the layout is unverified. The researcher does not run these checks or pass their output back. [Local inventory](../scripts/inspect_environment.py)

For Orca Inline Visuals, use the runtime-provided `orca-chat-visuals` Skill and the session-provisioned `ORCA_CHAT_SCRATCH_DIR` only if that conversation exposes both and can write its own scratch directory within existing permissions. Apply this independently of workspace write access. Follow the supplied Skill and emit its marker as a standalone line in the reply, outside a code block. For example, `::orca-visual{file="workflow.html" title="Project flow"}` places the visual at that point. Use a fresh `.html` basename and keep each file below 512 KiB on the reviewed builds. Keep the file internal to that session, with self-contained HTML, CSS, inline SVG or small local scripts. Use only data approved for this conversation. Leave out external requests, dependencies, local file references, links and tracking. Never set the scratch variable yourself, use another chat's path, or expand file or network permissions for presentation. When the Skill, renderer, or silent scoped write is unavailable, use the best confirmed in-chat format. Use a static alternative or label controls as illustrative if scripts have not been verified there. Avoid prompting for a scratch write solely to present an explanation. [Settings](https://orca.dev/docs/settings) · [Orca Mobile](https://orca.dev/docs/mobile) · [Installed-version visual Skill source](https://github.com/stablyai/orca/blob/v1.4.288/resources/native-chat-visuals/skills/orca-chat-visuals/SKILL.md)

**Keep consent proportional.** If the researcher explicitly requests an interactive delivery or setup test and its behavior matters, use Orca's official one-time file-change approval when available. Name the current tab and the one temporary visualization file in plain language. Give the expected outcome and ask the researcher to approve only that single file. Never request a shell escalation, directory grant or a change to the session mode for a visual. After approval, finish the same reply and check that it contains the marker for the file actually written. A one-time write approval does not authorize later writes. Where a required approval or interaction is unsupported, keep the entire design understandable in the current reply.

Treat authoring, test-browser rendering, visible placement in the actual reply, and control behavior on the intended device as separate observations. The presence of a marker or file alone establishes authoring. The [pilot](runtime-pilot.md#verify-communication-and-collaboration-readiness) describes the acceptance check.
