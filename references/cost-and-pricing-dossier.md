# Cost / pricing dossier ("this is cheaper than X")

Use when the deliverable argues a price, a total cost of ownership, or a switch case
("short the recommendation", "why buy this instead of the incumbent"). The claim is
numerical, so it needs the same quote-anchoring as a fact table plus a runnable model
the judge can execute.

## File layout

    <deliverable>/raw/cost_evidence.json   published figures, each quote-anchored
    <deliverable>/raw/cost_model.py        runnable, stdlib-only, prints the table
    <deliverable>/raw/costs.md             the case, with the model output pasted in
    <deliverable>/raw/switch_interview.md  decision rule + questions, written first
    scripts/verify_costs.py                the judge (runs the model, diffs the paste)

## Evidence rows

`{id, item, figure, currency, unit, quote, url, snapshot, date_seen, confidence,
estimate}`. Two kinds only:

- `estimate: false` - published, and the quote is a verbatim (whitespace-squashed)
  substring of the frozen snapshot. `figure` must be non-null and `unit` present.
- `estimate: true` - your own number. The reasoning lives in the model as a named
  constant with a comment giving the basis; it never appears in the evidence table
  as if it were published.

**An unpublished price is a row, not a gap.** The incumbent quoting only on request
is itself the finding: `kind: "absence"`, `figure: null`, `status:
"unverified_no_public_price"`, and the quote is the page's own words ("pricing
scaled to your volume"). The verifier asserts that exact triple, so a later session
cannot quietly fill the null with a plausible number. Without the `kind` tag the
check reads as `estimate=false but figure is null` and tempts a backfill.

Use a competitor's published list price as an explicitly-labelled proxy for the
unpublished one, name the proxy in the document, and state the plausible error band.

## The model

- Named constants only, each annotated with an evidence id (`PUBLISHED, CE-11`) or
  `ESTIMATE` plus its basis. A ratio the reader cannot re-derive is not an input.
- Print a table with more than one column of volumes. Fixed human cost (setup hours,
  maintenance, a support retainer) dominates at low volume and inverts the verdict:
  the same self-hosted option cost about 4.5x the SaaS per transaction at 1k/yr and
  about a fifteenth at 100k/yr. A single-volume table hides the crossover, which is
the only part of the answer the buyer cares about.
- Publish the maintenance hours as a share of the builder's real weekly budget
  (e.g. "48 h/yr is ~9% of a 10 h/week capacity"). That sentence, not the licence fee,
is what kills or keeps the plan.
- State the legal floor: the things this product cannot sell without a licence
  (qualified signatures without a QTSP, certification bodies, registrar status).
  A cost model that omits the part of the offer the buyer must still buy elsewhere
  is a sales document, not an analysis.

## The judge

`scripts/verify_costs.py` runs `cost_model.py` with the interpreter, reads the fenced
`text` block in `costs.md`, whitespace-squashes both and requires equality. Every
number in the prose is then provably the model's output, not a transcription that
drifted when an input changed. Also assert: the quote of every published row is in
its snapshot, the absence rows carry the triple above, and the document has a
"what is unmeasured" section (a cost table with no unmeasured list is an estimate
wearing a table).

## The instrument, written before the calls

Pair the model with a pre-written decision rule ("kill the project if two of three
respondents answer no to Q4 and no to the price band") and a role-based question
set (10-12 questions, asked of a CTO, a compliance lead and a QTSP reseller). A rule
written after the answers is not a test. Two desk experiments carry the falsifiable
weight when interviews are not available yet: a recorded onboarding path (every
step, wall-clock time, the first price shown, with timestamps) and QTSP quote
requests that close the biggest unmeasured input in the model.

## Pitfalls

- A collector child that dies mid-phase leaves an evidence table plus a model script
  that raises on first run (an unbound variable in a helper) and no document at all.
  Run the child's own runnables before reading its narrative, fix the MODEL and not
  the numbers, then generate the document from the real stdout. Never transcribe
  figures out of the child's report: the report is the one artefact nobody checked.
- Per-transaction cost computed as annual cost divided by annual volume must be
  computed per model per volume. Reusing one model's denominator across the table
  produces a row that is arithmetically plausible and wrong.
- Labour rate: derive it from a published sector wage with the employer uplift made
  explicit, and label the uplift ESTIMATE. A round hourly rate invented for the
document is indistinguishable from the aspirational numbers the exercise exists to
catch.
