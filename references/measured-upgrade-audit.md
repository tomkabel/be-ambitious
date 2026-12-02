# Measured upgrade audit

Turn "here is a corpus (book, paper, spec, vendor doc) plus a project" into a ranked set of change proposals where every proposal is anchored to a defect you MEASURED on the project's own artifacts. Use when the ask is "analyse this <book/paper> and find upgrades for this repo". The failure mode is a book report that recommends everything the corpus contains; the success shape is five measured defects, three ranked fixes, two explicit refusals.

## Order of operations

1. **Count what you were given before reading it.** Size the corpus (lines, chapters, algorithm boxes) and state the load-bearing subset up front. A 27-chapter, 170-algorithm-box text supports roughly 5-8 sections for a 1,000-line additive scorer; naming the other 160 as skipped is part of the deliverable, not an omission.
2. **Find the project's own dataset.** Logs, fixtures, recorded traces, benchmark output. A JSONL decision/incident log is a rawer input than the corpus and is what turns "this design is questionable" into "this design is off by 0.04 at the threshold". If no such artifact exists, say so and drop to a lower rung.
3. **Measure every candidate defect before writing one word of the proposal.** A candidate that cannot be measured is not a finding; it is a redesign opinion and belongs in a separate, labelled section.
4. **Rank by measured value / effort and add explicit `REFUSE` and `ABSTAIN` rows.** An abstain row carries the number that justifies it ("8 decided records cannot identify 3 weights; LOOCV would be theatre").
5. **Write V over the proposal itself** (below), run it red, correct the prose, then ship.

## The audit harness

- Work from the scratch dir; import the module under audit instead of editing it:
  `sys.path.insert(0, "<skill>/scripts"); import rubric`
- Vary module-level constants in memory (`SEED`, `PERTURBATIONS`, thresholds) to audit an estimator without touching the repo or the frozen verifier. Restore them before the next case, and keep the mutation list in the report so the reading is reproducible.
- When the deliverable is a prompt rather than a patch, put the harness and V under the scratch dir and hand the user absolute paths. Writing an audit script into the repo silently changes the tree under review.
- Keep the repo's own gates as a baseline measurement taken BEFORE the audit (`test_rubric.py`, `check_trace.py`, contract tests, stdlib-only check), so "baseline green" is a measured fact rather than a memory.

## Estimator resolution test

Any verdict that is a Monte Carlo proportion compared against a hard cutoff (`stability >= 0.90`) carries three numbers that must all appear beside the point estimate:

- **(a) seed-to-seed sd at the declared N.** Re-run with `SEED = 1..20` over every case; report median and max sd. A median sd of 0.017 on a 0.90 cutoff means the number is quoted to one digit more than it has.
- **(b) reference error at high N.** Compare the declared-N estimate against a 100x reference. Report `max |error|` AND the mean with a sign count: "mean -0.003, 17/43 positive" is the honest form; "biased upward" from a hand sample of 12 is not.
- **(c) the interval at the cutoff.** Wilson 95% for the count the cutoff implies. At `p = 0.9, n = 400` that is `[0.867, 0.926]`, half-width 0.0295.

Verdict rule: if the cutoff sits inside the interval, every reading within roughly 0.87-0.93 is indistinguishable from the other side of it. Report the interval, and decide the band by interval overlap (`marginal`) rather than by the threshold.

Wilson intervals are ASYMMETRIC: at p=0.9, n=400 the interval centre is 0.8957, not 0.90. Quote the bound pair, never `0.90 +/- 0.03` — the symmetric form is a wrong number even when the half-width is right.

## Clustered correlation check

Sub-scores or ratings for `N` items inside `M` records yield `N*M` pairs that are NOT independent observations. Compute both: pair-level `r` over all pairs and record-mean `r` over records. Report the pair count and the record count together, and label the pair-level figure as pseudo-replicated. A finding that survives both (0.52 pair-level, 0.46 record-level) is real; one that exists only at pair level is an artifact of the clustering.

## Corpus to candidate upgrades

- **Measure the render's fidelity before you decide where equations come from.** Count the display-math blocks and read one known equation first. A text-rendered math book keeps its prose and mangles every formula (`DKL(P||Q) = sum x P(x) log Q P ( ( x x ) )`) and must be re-derived from the paginated original (`pdftotext -layout`, arXiv PDF, publisher PDF); an OCR/vision conversion can instead be LaTeX-clean with correct subscripts, in which case reaching for a PDF buys nothing. Check that a second render EXISTS before promising it — a corpus may be `.md`-only with no PDF anywhere in the tree, and then the validation method is the book's own printed numeric example (reproduce a number it states) plus one spot-checked equation, not a second render. State in the deliverable which render the formulas came from and how you checked it.
- Map each candidate section to either (a) a defect you measured, or (b) a capability the project demonstrably lacks. Sections that map to neither get one line in a "skipped" list with a count.
- **Prove absence by a recorded grep before proposing any capability.** An upgrade proposal's cheapest failure is recommending a primitive that already ships — a scorer that already holds Wilson bounds, a VOI probe, a single-rating systematic-error probe and a stability resampler makes a proposal for any of them fabricated novelty. Keep the grep output as evidence in the report. Read the code for source citations too (a docstring naming an equation from a book): an existing citation reveals which corpus the project already draws from, and it must resolve in the frozen text or be dropped.
- **Prefer the project's existing primitives.** When the codebase already resamples weights, then value-of-information, confidence intervals and sequential stopping are additive ~50-line changes; a new solver is a dependency and a new failure surface.
- Carry the project's hard constraints as gates in the proposal, not footnotes: language floor, no-new-dependency rule, fixture requirement, contract tests that bind prose to code. A proposal that violates one is not a proposal.
- Theory that reframes the measured problem beats theory that adds a feature. A timeout rate in the log plus an information-gathering-action chapter is a stronger finding than any additional algorithm from the same chapter's toolbox.

## V over the proposal

One script, one `claim(name, quoted, actual)` table, three groups of assertions:

1. **Machinery resolves** — every path, symbol, constant and their measured values exist in the source (regex over the file, `getattr` where importable).
2. **Citations resolve** — every chapter/section/article named exists in the frozen corpus's own table of contents or snapshot text.
3. **Numbers recompute** — every quantitative claim in the prose is recomputed from the primary artifact (log, module) inside V, not copied from your notes.

Add `--mutate`, which flips the sign of every quoted number and must produce a failure per claim; the FAIL count proves the checks are not vacuous. Exit non-zero on any failure and print `V: n/n checks passed`.

Expect V to fail on the first draft — it is written to catch your own arithmetic and did (a chapter regex that matched 0 of 27 TOC entries; a symmetric interval quoted where the true pair was `[0.867, 0.926]`). Fix the PROSE and re-run; editing V to accept a wrong number voids the write-protection claim.

State the blind spot in the deliverable: V recomputes the same formulas the analysis uses, so a defective formula passes. Put one independent second reading beside it (the high-N reference estimate, an alternative ordering, a strict gate table) rather than letting V's green stand alone.

## Pitfalls

- A first hand-sample of a stochastic estimator will suggest a direction that the full corpus refutes. Run all cases, count the signs, then claim a direction — and keep the correction visible instead of quietly dropping the earlier claim.
- npm-style `node_modules` under a repo will swamp a `grep` for domain words (`likelihood`, `learn`). Scope searches with `--include=*.py --include=*.md` and exclude the tree, or the "this does not exist" conclusion is a search artifact.
- `git status` before and after: probe leftovers in the repo root (`input.json`, `pk_options.json`) are evidence the analysis was run, not part of the deliverable, and must not be committed or edited. Reconcile a dirty-tree claim by HASHING rather than re-reading status: a `git status` that lists files as modified while `git diff --stat` prints nothing is a stat-cache race — settle it with `git hash-object <path>` against `git rev-parse HEAD:<path>`. A session snapshot's "N modified" is a stale count like any other brief number, and an audit that opens by repeating it starts on a false premise.
- **A gate that is already RED at HEAD is baseline, not your finding — and the tempting repair mutates the judge.** A contract test whose assertion still expects the artifact path an earlier commit replaced (generator writes `demo.svg`, README embeds `demo.png`) fails for a reason unrelated to your corpus, and the cheap fix edits the assertion, which is exactly the judge-mutation this protocol forbids. Repair the artifact, or layer a stronger check that still ties the shipped file to real generator output — deleting the assertion to go green voids the gate's value. Report the red in the baseline table and do not count its repair as an audit win.
- A prompt that names book sections, files and symbols must have every one of those names verified by V; an unverified section reference in a prompt reads as verified to the next agent.
