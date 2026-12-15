# Align on the product before development

A researcher who is new to development cannot tell which unstated detail will matter later, or which part of a proposal deserves a close look. A description that both sides accept can still stand for two different products. Finding those gaps is the Architect's job. Do it before development starts, when a correction costs one message. After development starts, the researcher wants what was agreed and is consulted only when that would change.

Use this guide in every Mode, together with the [product lifecycle](lifecycle.md).

## Lead the alignment

Do not close alignment by asking whether anything is missing. The researcher answers from the picture in their head, which already contains the missing parts. Work through the points where a silent assumption grows into a different product. Take them in order of consequence, one or two per reply, each with something concrete to react to. A long questionnaire is not alignment.

| Product | Points to settle before development |
| --- | --- |
| Database, atlas or catalogue | What one row or entry stands for. What evidence fills a cell and who judges it. How full the first release should look. What is included and excluded. How an empty cell differs from a negative finding. How several records combine into one displayed value. |
| Analysis tool | Accepted inputs and their units. The unit of analysis. Defaults and who may change them. What a result lets the reader conclude. What happens with missing or out-of-range data. |
| Research or report assistant | Which sources count. How a claim is attributed. Length and structure of the result. What the assistant must decline to conclude. |
| Any visual product | Which quantities are carried by position, colour and size. What the first screen shows. What the reader does next. |

Add the points this product needs. Record each settled point as a rule with the researcher's reason, not as a list of the examples that led to it.

For a detailed brief, start with a compact map of the proposed product that the researcher can inspect in the chat. Show its main screens or outputs and how the user moves between them. Name a provisional set of included and excluded items and say which still need a survey. Show the consequential assumptions separately from the researcher's stated requirements. Resolve one meaningful contrast at a time. Before asking to build, show a concrete example of each promised encoding or interaction working in the mock, including what happens when evidence is sparse. A mock matrix needs distinguishable sample colours and sizes if those are part of the intended comparison. Label the sample values. Keep approval open when the researcher has only seen prose describing a visual effect.

## Ask with concrete contrasts

Ask about a boundary case instead of asking for a definition. Show two versions of the same small example and let the researcher choose. Their reason is usually the rule.

**Example (synthetic).** A catalogue lists experimental models. Asking "how should a model be defined?" gets a vague answer. Asking "the same compound given to cultured cells and to live animals: one entry or two?" gets "two, because the available measurements differ". That reason settles other cases as well. The same treatment in cells from two species is one entry with two variants, and a three-dimensional tissue model with its own measurements is a separate entry.

Write the rule down with one case on each side of the line. Treat examples in the researcher's request as examples. Do not derive the rule or the scope from them without checking.

A facility-run planner is another example. Compare a daily schedule showing one row per instrument run with a list showing one row per sample. A sample appearing in two runs changes which rows are counted and what someone can schedule. Show both results when the operating unit has not yet been agreed.

## Show real content early

Use a small deliberately sparse example to show what the proposed evidence rules actually fill. Inspect source-backed records where authorized. Label actual examples, synthetic values and unverified coverage separately.

- **Scope inventory.** List by name what the first release will contain and what it leaves out, from a survey of the field and not only from the names in the request. The researcher can spot a missing entry in a list within minutes and cannot be expected to recite the list unprompted. Preserve the reviewed list with the annotated mock or in the same alignment record. An inventory is provisional until its named coverage and exclusions have been reviewed.
- **Actual examples in the mock.** Fill a few entries with real content under the proposed rules, next to the synthetic ones and labelled as such. If the rule "show only what one verified source supports" leaves most of the screen empty, the researcher sees it now.
- **A counterexample.** Show one plausible version the product should not become, such as a text list where a matrix was intended. A wrong example is easier to reject than a right one is to describe.

## Make the mock the reference

Mock every requirement whose result the researcher will look at. Start from the intended screens or results and map their regions to all visible requirements. The helper treats a requirement as visible by default. Use `researcher_visible: false` only for internal deliverables with no researcher-facing effect. A product that is visual gets a rendered or interactive mock. Use a concrete textual output for a text product. Where in-chat rendering is unverified, show the same proposed states with a compact in-chat comparison, label the fallback, and keep visual approval open if the difference is still hard to judge.

Give the mock an assumption list in two columns: what the researcher said, and what the Architect assumed in order to draw it. The second column is where the researcher should look.

## Know when alignment is done

Once feedback establishes a rule, use an unfamiliar case in a following design reply. Before asking for approval, predict how the agreed rules handle unfamiliar cases that could change what the researcher sees or concludes. Choose the cases by consequence and cover distinct material uncertainties. Show the expected output and why. Collect feedback on related cases together. When a prediction is corrected, update the affected rule and test a new case that could falsify it. Record which cases the researcher actually confirmed. A proposed prediction or an unanswered question is still open.

## Keep the agreement during development

**Visible-change test.** For any decision during development, ask whether it changes what appears in the approved mock or what a reader can conclude from it. Refer a material difference outside agreed intent or delegation to the researcher. Apply already agreed behavior and routine delegated choices without asking for another decision. Storage engine, file layout, build and test tooling pass the test without a question. The unit that becomes a row on screen does not, however technical it looks. The test replaces the judgment "is this scientific or technical", which is where quiet drift starts.

**Show a decision as a change to the mock.** Present each option as the affected part of the mock before and after, using the same example. A label such as "recommended" does not replace the picture. A decision that removes a visual encoding (fewer colour grades, a fixed marker size, a number replaced by a sentence) says so in those words. Track each change against the original approved baseline. Before accepting another potentially cumulative change, compare the proposed combined screen and its scientific interpretation with the original. Raise a drift that changes the agreed product even if each earlier choice was small.

**Tie new scope to the mock.** Map new data collection to the names, coverage axis and approved views it serves. Within an agreed scope, source selection and routine data additions can proceed. A new coverage axis, change in population or evidence standard, or new product feature needs the affected output shown and a material decision.

**Show the first real output.** Choose one visible requirement that can expose a consequential mismatch between the intended product and the implementation. Compare candidates with the design peer. Consider how important the result is to the user and the scientific purpose, where an assumption is most likely to be wrong, and how much rework correcting it later would cause. Prefer the smallest actual input-to-output example that lets the user decide. For a forecasting report, a real low-confidence case that could prompt the wrong action carries more information than a polished empty report. Use a representative case rather than finishing the full dataset for that requirement. Show the actual output beside the mock in the conversation and record the researcher's review. Until then, hold broader implementation and data expansion. Bounded feasibility checks and reusable planning can proceed within their own authorization. The check asks one thing, whether this is what was agreed, and takes a few minutes.

**Compare at acceptance with the researcher.** A comparison written by the AI that built the product does not close a visible requirement. Show the delivered outputs beside the mock and record the researcher's review. One review can cover several outputs if it identifies them.

## What the checks require

The [lifecycle helper](../scripts/check_lifecycle.py) refuses a product Goal or an implementation batch unless the baseline and checkpoint hold the following. Field details are in the [lifecycle fields](lifecycle.md#checkpoint-and-helper-fields).

- The mock covers every requirement unless it is explicitly internal.
- The mock records its `form`. A `text` mock records why.
- `mock.alignment` points to one hashed reviewed record covering the named scope, cases, concrete examples, assumptions and remaining limits. It can be part of the annotated mock. The approval refers to actual researcher feedback.
- The baseline names one `first_output_requirement`. The first-output checkpoint is bound to this baseline. Work outside that slice waits for the attributed review of its actual output.
- `mock_alignment` evidence at acceptance carries the researcher's review.

The helper checks the recorded scope, references and file contents. Ground attribution in the actual conversation or review record. The researcher and independent reviewer assess the quality of the comparison.
