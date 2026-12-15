# Keep the project moving with a Codex Goal

The project outcome, intellectual delegation and evidence live in the project record. Reuse a compatible continuation mechanism in an existing project. For supported Codex environments, set up a finite native Goal by default in every Mode where that scope is agreed. Codex persists the Goal on the confirmed Architect thread. Where Orca is used, its Runs and Tasks track work contributing to the goal. Other environments may expose different continuation controls or need an operator to resume from the record. Verify an actual subsequent action before claiming continuation. [Codex Goal architecture](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex)

On entry to Mode 3, offer the [separate Project Observer](observer.md). Its read-only reporting task, cadence, and consent are independent of native Goal activation and continuation. A paused or unavailable Observer does not change the agreed development scope.

## Explain the current Goal

Use a plain-language name for the current Goal and connect it to the actual roadmap phase in the checkpoint. At activation, a material change, or an end or interruption, explain its purpose, work the AI is taking on, the decisions reserved for the researcher, what counts as done, its observed native state, and the next Goal or milestone. State the event that would stop or require consent when it affects the next work. Distinguish a completed Goal from an error, authorization wait, pause, or resource limit. If an ordinary turn is the only available route, say what can happen in the conversation and give the exact supported resume step when needed. [Status reporting](communication.md#report-status-and-the-next-action)

Keep the Persistent Product Objective and its acceptance criteria durable. The roadmap maps unmet criteria to bounded milestones and native development Goals. Tasks carry out parts of a milestone. A setup or verification Goal tests the environment. Verify the actual native objective and lifecycle on the intended Architect thread. Close its bounded work with the appropriate scope, including proof of concept, prototype, partial implementation, verified feature or milestone. Declare an initial release or final product complete through the acceptance gate below.

## Verify product acceptance

Recover already agreed criteria from the user's requirements, Charter, Handoff and decisions. Use the release scope the user intended, including concrete coverage for kinds of data, sources and quality. A growing repository can have a bounded first-release data scope. Derive reasonable details within the existing intent. Confirm only material uncertainties and scope changes. Keep the source rationale, scientific intent and component with each requirement. Record implementation, observed verification and unresolved work separately.

After [product agreement](methodology.md#discover-and-agree-on-the-product), store one approved block in `SYNORA.md` with a reference to the approved mock, validated product revision, scope and resource agreement. Adopt an existing checkpoint in place and retain its text and evidence. Reuse a recorded agreement. Keep an unapproved design in the proposal or Handoff. Add the [approved lifecycle records](lifecycle.md#checkpoint-and-helper-fields) to the same block. The following miniature excerpt shows the requirement fields and omits the lifecycle object for brevity.

```synora-acceptance
{
  "objective": "An evidence browser with traceable observations",
  "release": "pilot-v1",
  "scope": "initial_release",
  "approved_by": "researcher",
  "approval": "Reference to the agreed Charter and release data scope",
  "requirements": [
    {
      "id": "evidence-ui",
      "component": "Evidence viewer",
      "criterion": "Navigate to the result and see its value, source and inference limit",
      "reason": "Readers need to inspect the evidence",
      "intent": "A measured result cannot establish causality",
      "requires": {"function": "release", "scientific": "release", "access": "release"},
      "depends_on": []
    }
  ]
}
```

Run [check_acceptance.py](../scripts/check_acceptance.py) with the approved project directory to compute its digest. Record that digest with the actual scope agreement. At a boundary pass `acceptance.approved_digest` from that record. For a new product Goal, provide the agreed digest as `acceptance_digest`, the product context and the `requirement_ids` it serves to the preparer. Keep an existing Goal and its evidence. Reconcile missing lifecycle facts before handing off unattended work or activating the next product Goal. Preserve scope definitions. Any deferral has an entry under baseline `deferrals` keyed by the original ID with `approved_by: "researcher"`, `decision` reference, `reason` and `target_release`. Record the revised agreed digest when the researcher agrees to a scope change.

The boundary plan carries `acceptance.progress` keyed by requirement ID. Use `not_started`, `design_in_progress`, `designed`, `implemented`, `partially_verified`, `verified`, `blocked` or `explicitly_deferred`. Record `evidence` keyed by the required checks. Each entry has `scope` (`prototype`, `synthetic` or `release`), the local `receipt` path, its `sha256`, and `artifacts` mapping reviewed product file paths to hashes. Capture real browser, test, delivery and review results appropriate to the requirement. An independent check needs its actual `reviewer` and an `implementer` on the progress entry who is distinct. Define checks such as `function`, `data`, `scientific`, `technical`, `independent`, `access` and `delivery` across the applicable requirements. Keep data checks separate from interface checks.

For an unmet requirement, supply its charted `next` action only after checking scope, resource availability and its dependencies. Ready actions can carry a prepared `development_objective` for that requirement. A known decision or blocker uses the usual `user` or `blocked` action. After a finished milestone, the check can select an eligible ready requirement ahead of diagnosed holds. If no bounded objective is prepared, prepare one or work within the current turn. If no ready action is recorded, triage unmet criteria and describe any actual hold. Older products without a baseline can continue authorized work while it is recovered, with product completion unestablished.

The gate checks consistency with the agreed digest, evidence checks and current files. It cannot authenticate a recorded approval or determine whether an artifact proves a scientific claim. Use actual review and runtime evidence for those judgments. Keep the agreed digest separately attributable so a changed checkpoint cannot silently reduce scope.

## Move from setup to project work

1. Check which setup criteria passed. Read the product record, delegation, permissions and resource limits. Find the first authorized action. While product agreement is pending, advance eligible design and present the next decision or the complete proposal for approval. A delegated scientific design comparison can proceed while implementation awaits protected access.
2. In the same turn, run the [continuity check](#check-development-continuity-before-ending-the-turn). Take its action. If the next authorized milestone has no active development Goal and the native tool is available, activate it and read it back before ending. Preserve the completed setup receipt separately.
3. When automatic activation is unavailable, do eligible work in this turn. If further work needs the researcher, give the one supported action or reserved decision. When an obstacle prevents further work, explain what would allow returns to development. A prepared objective and a progress report cannot wake an idle conversation.

## Activate the first Goal

1. After the handoff and essential workspace and permission checks, recover the approved product revision, scope and researcher decision from `SYNORA.md` or the established record. Read the approved baseline back in the confirmed workspace before registering the new product Goal. If the current chat cannot verify the workspace or persist or read that record, transfer the existing approval to the protected Architect conversation first. If product approval is pending, follow [product discovery and agreement](methodology.md#discover-and-agree-on-the-product). A separately authorized setup or exploration Goal stays within that earlier scope. Include concrete evidence for completion, work and cost limits, and the next eligible work. Hold new work when quota, time or shared compute cannot support the agreed run.
2. Inspect the actual Architect thread with the native Goal status tool or `/goal`. Reuse a matching active Goal. Preserve the current state if it is paused, blocked, or budget-limited. Reconcile a different objective with the user's decisions before touching it. Keep the recorded thread, workspace, objective, and Orca work consistent.
3. For a new Goal, use [the preparer](../scripts/prepare_goal.py) with the approved project directory and `--agreement <json-file>` or `--agreement -`. Derive `outcome`, `limits`, `scope`, `done_when` and `mode` (default 2) from the project record. Use `goal_kind: product` with the verified baseline digest from the approval record, product context and requirement IDs. Supply the checked `boundary` for the exact requirements. Use `goal_kind: setup` or `goal_kind: exploration` for a separately authorized bounded exercise. Use `native_request.objective` with the native Goal tool on the confirmed Architect thread. If validation reports a mismatch or missing approval, reconcile the record before activation. A different call must not bypass a failed check. On a surface with no way to run the helper, direct native activation requires verified workspace and thread, actual approval, the same validated baseline, scoped requirement and work admission checks, completion evidence, objective length and credential checks. Include `Agreed baseline: <digest>` and `This milestone addresses:` on consecutive lines followed by the approved requirement IDs as a Markdown list. Record the checks and read back the exact actual objective and state. Use runtime hard limits only within authorization. [Native Goal parameters and objective limits](https://learn.chatgpt.com/docs/app-server#manage-a-thread-goal)

For an Orca-bound project, run the preparer inside that Codex Architect conversation with its registered ID as `--orca-session`. It requires a matching [local workspace binding](orca-bootstrap.md#4-pass-the-handoff-once-and-let-the-execution-agent-lead) and rejects IDs from other sessions. A standalone Goal exercise on a raw provider conversation can establish that provider's continuation behavior. Record the separate Orca binding and registration evidence before counting project Goal readiness.
4. If the AI cannot activate the Goal directly and this Codex surface requires the user's supported action, guide them once to the **Codex Architect** composer. Provide a ready-to-paste `/goal <objective>` based on the same agreement. Preserve the objective and its baseline delimiters. If the composer cannot submit that objective, keep the approved work in the current turn or use another verified scoped control. They should see the active Goal in that thread after submitting. If the surface has no Goal support, keep continuity through the current turn and any verified Orca completion events. Record the missing capability and the extent of automatic continuation observed.
5. Record the effective thread and Goal state, agreed limits, next work, and relevant Orca Run in the checkpoint. Distinguish a prepared objective, a directly observed active Goal on that thread, and an observed next action after the intended Task. A native Goal can track authorized independent work while another capability is pending. Use the [readiness checks](readiness.md) to report the Goal and collaboration independently of Mode 2. During a continuation pilot, execute only approved synthetic work.

Keep a project's development Goal separate from a synthetic test Goal. Record a finished test as complete and preserve its continuation evidence. Check development Goal activation separately. Keep a development Goal active while its agreed milestones still have meaningful authorized work. A completed goal, a ready-to-run goal, and a project milestone each need their own evidence.

## Check development continuity before ending the turn

Run the [checker](../scripts/check_continuity.py) after setup, after a material result, on resumption, and before ending an Architect development turn in any Mode. Keep ordinary questions short. Verify the actual current thread, remaining criteria, permission and capacity for the next proposed work. Supply the [product work boundary](lifecycle.md#checkpoint-and-helper-fields), including a scoped pause record if one is in force. If the checker returns a hold, carry it out through the verified project controls and read back actual state. Choose eligible independent work before stopping because another branch needs a decision.

| Decision | Action |
| --- | --- |
| CONTINUE | Take the indicated action now. For activation, pass the returned `native_request.objective` to the current thread's native Goal tool, read back the Goal and rerun the check. Without a verified wake, perform the next task in this turn. An independently proven Orca wake can also carry specific assigned work when its scope, delivery and completion-to-wake path are confirmed. |
| ASK USER | Ask the one reserved scientific question or give the single supported user action, its location and expected result. Finish independent work first. |
| BLOCKED | State the impact, cause, owner and observable resume condition. Honor the user's project stop and native pause or limits. Verify the native state if the runtime needs to pause. |
| COMPLETE | Report the returned scope. A bounded milestone can close independently. Release or final-product completion needs all baseline requirements verified or explicitly deferred in the approved scope. Close a matching active Goal through its native control and verify the result. |

Prepare a current local JSON plan from the checkpoint:

```json
{
  "phase": "Scientific design",
  "thread": "<actual Architect thread>",
  "project_directory": "<canonical current project root>",
  "setup_objective": "<exact setup objective, if known>",
  "development_objective": "<exact prepared native objective>",
  "product": {
    "objective": "A research evidence browser that exposes each observation and its sources",
    "component": "Evidence viewer",
    "milestone": "Verify measured values and inference in one displayed record",
    "output_effect": "Readers can see which methods and evidence support each interpretation"
  },
  "next": {"status": "ready", "action": "Compare two delegated designs"},
  "runtime": {"activation": "native"}
}
```

Use `python3 -B check_continuity.py <plan> --project <approved project root> --thread <current Architect thread> --native <live receipt>` inside the execution environment. From Orca use `--orca-session <acting Codex session ID>` so the workspace binding and caller are verified. Use `--standalone` for a verified non-Orca project. The receipt contains `thread` (the thread queried), `observed_at` (Unix seconds when the live query returned), and `response` (the native `thread/goal/get` JSON-RPC response). If the current thread tool exposes the Goal as an object, keep its native fields and wrap the object in `response.result.goal`. Pass a scoped null only after a successful lookup. Read the current Goal again if the receipt has aged by more than two minutes, or if you suspect a concurrent change. Keep native mutation on the acting Architect thread. Resolve an unrelated active Goal with the researcher before replacing it.

When observed, pass `--turn` with the native follow-up fields `thread`, `goal_objective`, `goal_created_at` from the matching receipt, `turn`, `automatic_goal_turn: true` and `new_user_messages: 0`. Derive them from actual runtime turn and input events. A verified same-thread setup follow-up in this format can be carried as `verified_setup_followup` in the plan. With a matching active development Goal this can justify waiting for its first native turn. Report that first turn as pending until observed. A previously completed development objective awaiting the next authorized milestone may be identified by its exact `previous_objective`.

Use `next.status: "product_approval"` with `action` and `expected` when the presented product is ready for the development-start decision. It needs no development objective and returns a user decision without a native request. When a revision requires pausing an existing Goal that includes dependent work, pass that Goal's exact objective as `development_objective`. Plans for a first approval leave it absent. After assent, bind a fresh plan to the approved baseline and take the next authorized action in that turn. Use `"user"` for other reserved decisions, `"blocked"` with `reason`, `owner` and `resume` for an obstacle, and `"none"` with `completion_evidence` for verified completion. When a matching active Goal still includes dependent work and the check returns `hold_native_dependent_work`, record the dependency and use available Goal controls to hold it. Avoid dispatching work that depends on the answer. A runtime-wide obstacle uses the same three fields under `runtime.blocker`. An explicit stop uses `runtime.user_stop: true` and `resume`. Native stops need their resolution `owner` and `resume`. Use `runtime.activation: "user"` with `user_action` and `expected` only for a verified user-only route. Use `"unavailable"` otherwise and do eligible work now. If the ordinary turn must stop because its actual limit was reached, give the concrete obstacle and smallest supported way to resume.

Include `product` and the confirmed acceptance progress when checking product work. If the active Goal promises to satisfy complete acceptance criteria, include those IDs in `goal_completion_requirement_ids`. Include all required IDs for a Goal that promises the agreed release. Leave this field out for a narrower deliverable that only advances those criteria. The checker can then keep the current Goal open and select work it still owes after an individual task ends. Reuse compatible active Goals. After a satisfied milestone, use the returned next action or record a concrete blocker. An unsupported prose completion claim provides no product acceptance evidence.

Give a genuinely reserved question a stable `next.decision_id`. When the researcher answers and the first follow-up is authorized, pass `answered_decision` with the same `id`, `answered_by: "researcher"`, `state: "pending"`, the actual answer reference as `evidence`, and a concrete `next_action`. The checker uses this action only when replacing a stale matching question or when the same decision is still marked as pending in `next.decision_id` at milestone closure. Record `state: "applied"` once the action is done. Delegated AI decisions go directly to ready work. The attribution fields record actual authorization and cannot grant it. A different question, actual blocker or user stop has its own handling. Carry the answer into the current Goal or the next authorized one. Recording it without executing or verifying a wake leaves work waiting.

Exit status 2 requires further action in this turn. A diagnostic failure proves nothing about the running Goal. The checker reads supplied evidence and never starts a Goal or controls the host. The native scheduler or a verified Orca wake performs continuation. Adopting the package requires no new hook, service or shared setting.

## Continue after results and decisions

- After the researcher answers, reconcile the answer with the product objective and exact affected work. Act in that turn within confirmed authorization or establish an actual next runtime action. If automatic resumption is unavailable and immediate work cannot proceed, explain the remaining obstacle and what would resolve it.
- On an actual Orca result, correlate the Run, Task, Dispatch, actor, and expected artifact. If the file-only reviewer cannot send a completion message, verify a native stop event and the attributed report, or recover the scoped artifact when the runtime permits. Establish what actually wakes the Architect on this surface. Validate the result before resolving task-local blockers and selecting the next meaningful work. When a Run has stopped, confirm the status and open or reuse the next approved Run under the same Architect Goal. An empty queue prompts a check of dependencies and the next milestone.
- Keep normal design conversation in the selected mode. A choice about product intent pauses that work and its dependencies. A tool prompt pauses the operation it controls. Use a free, authorized existing role for independent work. Codex can continue an active Goal at an idle boundary within its limits. A busy thread and queued input can defer continuation. Use the Orca role already available for work that can truly run in parallel. [Codex continuation behavior](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex)
- Choose work with a clear connection to the outcome. When the user asks to stop the whole project or the approved resource boundary is reached, apply the [project pause procedure](lifecycle.md#pause-and-resume-the-project) and verify the stopped cohort. Save the exact remaining evidence and affected dependencies. When only a capability is missing, report it and keep legitimate unrelated work running.
- When the agreed outcome is complete, verify the criteria and close the Goal through the supported completion action. When meaningful work is exhausted, record the precise reason and return control through the supported state. Respect native blocker thresholds, budget stops, and user-controlled lifecycle actions. On a runtime with a three-turn blocker threshold, check independent work each time and set `blocked` only after the same true impasse repeats as required.

## Recover the existing Goal

Return to the same Codex Architect thread, using saved session history or `/resume` if needed. Inspect `/goal` or the native status tool, compare it with the saved checkpoint, and inspect the existing Orca Run before sending any work again. Resume at the first unresolved step supported by current evidence. Keep the previous outcome and accounting when the original Goal is still present.

The Codex CLI exposes `/goal` to inspect, `/goal pause` to suspend, `/goal resume` to resume an eligible Goal, and `/goal clear` to remove it. Desktop surfaces can expose equivalent controls. Use them when the tool requires the user to act, and name the exact existing thread and Goal. If a spent budget or a changed objective requires further delegation, keep the project record and ask once for the specific change. [Codex lifecycle controls](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

Use the [continuation tests](runtime-pilot.md#verify-goal-continuation) to measure what the actual surface can do after a Task, an idle turn, a restart, and an approval delay.
