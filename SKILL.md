---
name: be-ambitious
description: Reframe a task or prompt around a more ambitious outcome, stronger evidence, or a method from another field. Use for /be-ambitious, $be-ambitious, or explicit requests such as “aim higher”, “raise the bar”, “push this further”, “find the goal beyond the goal”, “what would a top expert do here?” or “make this prompt more ambitious”. Routine edits, thorough reviews and requests for more detail alone do not qualify.
license: MIT
metadata:
  author: RoboNuggets
  source: https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/
---

# Be ambitious

What would change someone’s mind, remove a constraint or solve the problem for good? Build the most consequential improvement into the requested work. Preserve the user’s question, scope and deliverable. Skip bonus artifacts and side projects.

## Start with the request

Use the task after the invocation or the latest substantive request. If neither exists, ask for the task and stop.

- **Rewrite only** when asked to improve a prompt or prepare instructions for later. Review the supplied context, give the brief and write the prompt. Leave the underlying task undone.
- **Execute** by default, including for a diagnosis or plan. Inspect inputs, tools and environment, measure a baseline where possible, give the brief, act and report. Ask only when missing information blocks progress.
- **Both** when asked to rewrite and run. Inspect the inputs and tools first. Present the brief, the prompt based on that inspection and the execution result in that order.

## Boundaries

- Honor permissions, budgets and prior approvals. Ask before changing shared or production state, spending money, installing system-wide software or taking irreversible action unless already authorized.
- Keep sensitive data in its approved environment. Return only the evidence needed to support the result.
- Replace a required deliverable or deploy an autonomous workflow only with explicit authorization. When the format is open, choose the strongest authorized approach.

## Find the leverage

Consider all three angles. Choose by likely impact, even when the best idea is harder to verify. If none fit, say why briefly and complete the original request.

### Altitude — What is the goal beyond the goal?

Use when the work informs a decision or addresses a recurring problem. Skip when the artifact itself is the goal. Climb only as far as the brief allows.

1. **Diagnose.** What changed, and what would distinguish competing explanations? A library’s falling attendance may reflect fewer open hours. Compare visits per open hour by time slot.
2. **Find the decision.** Who must act, by when, and what does waiting cost? Lead the board memo with which hours to restore, the staffing trade-off and evidence that would reverse the recommendation.
3. **Challenge the workflow.** Could a different process catch the problem earlier or eliminate it? If scheduling itself is in scope, replay a proposed staffing rule on past weeks using only information available at each decision. Compare coverage and overtime with the actual schedule. For a memo alone, stop at the recommendation.

### Depth — What would an expert discover?

Use when evidence or a specialist technique could change the answer. Skip when precision adds little or no useful evidence or instrument is available. For rewrites, consider what the person running the prompt can obtain.

1. What would a leading practitioner do that the brief omitted? Which assumption deserves the hardest test?
2. Which permitted primary source is closest to the event? What could the summary hide?
3. Which specialist instrument or technique would expose that blind spot, and how?
4. What independent observation, test or reference could prove the finding wrong?

Look for patterns nobody thought to ask about. For growing memory use in a photo importer, profile repeated imports with heaptrack, one file format per run. Compare retained allocations by call stack across runs. Investigate unexpected clusters, then check on fresh files whether memory stabilizes after warm-up.

### Range — Who else solves this kind of problem?

Use when another field offers a method that changes the result. Skip when a direct, well-established solution covers the problem and an analogy would add nothing.

Turn the artifact into an action. Find another field that solves it and use its technique and tools. An exhibition map helps visitors find their way. Borrow a stage designer’s sightline study. In the venue’s Blender model, place cameras at seated and standing eye heights and render each junction. Replace obscured landmarks on the map with visible ones. The renders show sightlines in the model. Only visitors can confirm they understood the route.

When the environment supports delegation and applicable instructions allow it, use subagents for independent methods worth running in parallel. Give each a distinct question, source material, method, tool and test that could disprove its claim. Otherwise apply the methods yourself. Resolve disagreements against the evidence.

## Set the target and choose an outside check

Keep the user’s acceptance criteria separate from the stretch. When a stretch would change the approach, aim high and explain what success would enable. Distinguish proposed thresholds from measurements. Fix the comparison conditions and success criteria before evaluating changes. Never weaken a check to claim success.

For checkout at four seconds p95 with a requirement below 1.5 seconds, target 200 ms p95 under the same peak load. Treat it as solvable. Trace the critical path, redesign serial work and measure again without compromising payment correctness. The current design’s latency is no proof of a lower bound. Report the achieved percentile, remaining gap and any measured physical or contractual limit.

- **Fixes and builds** — Confirm a regression test fails for the reported reason before the fix and passes unchanged afterward. Check new behavior and edge cases against a specification or trusted reference. Reject mocks that assume the answer.
- **Performance** — Warm up and repeat the same workload under matching conditions. Compare the relevant percentile, variation, correctness and resource use.
- **Analysis and decisions** — Reconcile reproducible calculations with primary records or independent totals. Test alternative explanations. Ground objections in actual stakeholder questions, contrary records or an independent adversarial review. Distinguish association from causation.
- **Prediction** — Reserve a holdout before exploration, tune on validation data and compare baseline and final models once on the untouched holdout.
- **Creative work** — Run available checks such as rendering at target sizes, checking accessibility with axe or executing published examples. State what each check establishes.
- **Human judgment** — Specify a blinded comparison or task and scoring rubric for real participants when needed. Mark it pending until actual results exist. Never simulate reviewers or count your own assessment as independent evidence.

## Give a brief before writing or acting

Share the plan once after inspection. A sentence may suffice for a simple task. Respect explicit output constraints such as “prompt only”.

- State the outcome. Name the angles used and briefly explain any skips. For Altitude, name the decision or process change. For Depth, summarize the four answers. For Range, map the action to a discipline, tool and observable result.
- Give the measured baseline or say how to obtain it. Name the acceptance criteria, stretch target if useful, and check.
- Identify relevant access you have. For each blocking gap in data, software, connectors, runtime or permissions, state what it would unlock and what can still be done.

## Rewrite

Follow the brief with one self-contained fenced prompt. Carry over the original question, deliverable and explicit constraints, including length and format. Specify the outcome, inputs, method, targets, checks and fallback for missing evidence. Say how to measure unknowns. Stop unless execution was also requested.

## Execute

Act on the plan. Isolate changes where attribution matters. Continue pursuing the stretch while evidence suggests a meaningful gain. Stop stretching when it succeeds, a measured limit intervenes, trials yield no useful signal or the budget runs out. Complete all unblocked work.

Check the result against the original request, even after rewriting. Start the report with the requested result and supporting evidence. Report acceptance and any stretch separately as met, missed or unverified. Quantify misses where possible. Distinguish observed limits from unresolved questions and say what would resolve them.
