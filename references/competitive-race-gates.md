# Competitive-race gates: which capability can you own before the incumbent announces it

Use when the task is "find the gap in a competitor's product and ship into it" and the
deliverable is a **gated ranking**, not a feature list. The hard part is never finding
gaps; it is proving a gap is still open, that the buyer feels it, that you can build it,
and that you will still be ahead when the incumbent moves.

## Phase split (one read-only child per phase, parent owns the judge)

1. Incumbent-owned surfaces (site, docs, changelog/blog, repo org, registries, crt.sh,
   business register, careers).
2. Ecosystem (white-label partners, marketplaces, LSP/consortium member lists, conferences,
   job posts, public posts) plus the **base rates** of the incumbent's own past launches:
   earliest public hint to first official announcement, per launch, with URLs.
3. Local repo ground truth (what a slice would actually reuse, with real test output).
4. Forecasts plus an ACH matrix.
5. Compliance/legal dossier with its own verifier (see the SKILL body's citation rule).
6. Cost short-case plus a customer stress instrument (interview script + one desk experiment).
7. Adversarial red team over the assembled ranking.
8. The smallest shippable slice of pick #1, red-first on a branch.

Fan-out shape and child contracts: `references/evidence-snapshot-verifier.md`
('Variant: delegated collectors'). Each child gets its own `raw/<child>/snapshots/`.

## Eligibility is a dated fact, not an impression

- Freeze the incumbent's **documented set as of a date**: live pages plus Wayback `id_`
  captures, so "already announced" is decidable later even after their site changes.
- Date the first mention by bisection (`phrase absent at ts1, present at ts2`) and record
  `date: unknown` with the capture timestamp in `caveats` when the page prints no date.
- Give every capability a three-valued verdict — `announced` / `hinted` / `silent` — each
  carrying a signal id and a verbatim quote. A capability whose generic form is already
  announced ("X will be part of our hub") is **ineligible** as a race target; the race is
  only over the packaged, priced, interoperable form, and that distinction must be written
  into the row's `equivalent_capability_test`.
- A partner's marketing mention proves a *listing*, not an incumbent announcement.

## Staging leaks: the best lead-gate input is the incumbent's own CMS

An incumbent usually leaks before it announces, and the leak is machine-readable. Check these in order
before declaring a capability `silent`:

- **Creation vs modification metadata.** A WordPress-style REST listing
  (`/wp-json/wp/v2/pages?per_page=100&_fields=id,slug,date,modified,link,title&orderby=date&order=asc`)
  returns `date` = created and `modified` = last edited. A path whose `date` is a week old and whose
  `modified` is today is a page being prepared, not a page being maintained. Fetch the same rows with
  `&_fields=date,modified,content,excerpt` to get the body and its price strings.
- **Navigation membership is the announcement test.** Enumerate the nav items from the rendered page and
  compare with the page list: a live, indexable, priced page that no navigation entry links to is a
  staging leak. Write it as `status: leaked-unlinked`, never `announced`, and never `silent`.
- **Wayback CDX returning `[]` is proof, not absence.** An empty array for `<path>/` establishes that the
  page did not exist publicly at any archived moment, which makes the CMS `date` the first-appearance date
  rather than a bound. Freeze the empty result as its own payload — the negative is the finding.
- **A price on an unlinked page is the strongest lead signal available.** It says the SKU is packaged and
  costed, and that only the announcement (or a link) is missing. It simultaneously FAILS the lead gate for
  that exact capability (someone else can ship it next week) and OPENS the adjacent, narrower one — the
  layer the new page still does not cover. Rank the second, exclude the first, and say which is which.
- **CTA and benchmark sections date the copy.** "Request a technical demo", "Read the startup benchmark",
  "See the API example" mean sales-ready material; a page with a headline and no CTA is earlier.

None of this decides whether a leak counts as an announcement. That is a DEFINITIONAL call, so put it in
`resolution_rule`, apply it identically to every forecast row, and state the consequence: if an unlinked
priced page is treated as announced, the corresponding forecast is already resolved true and its
probability is wrong by construction. Recording the call makes the disagreement resolvable; leaving it
implicit makes the forecast gradeable only by re-arguing what the word meant.

## The gate table

Columns that earn their place: `capability_announced`, demand (score, threshold, basis),
feasibility (score, threshold, basis), compliance (`proceed` / `proceed_with_conditions` /
`blocked`, with the condition list), lead, `weeks_to_conservative_announcement`,
`weeks_to_availability`, `priority`, `status`.

- Thresholds are stated once and applied to every row; the verifier re-derives every
  `pass` boolean, so a row cannot be selected by editing prose.
- Demand must come from counted artefacts (issue counts with the query recorded, install
  numbers, procurement notices), never from adjectives. A noisy query (an unquoted OR
  term returning 5,905 hits) is labelled noisy, or dropped.
- `selected` requires: every gate pass, compliance not `blocked`, enough lead, and the
  capability not already announced.
- **Encode the brief's own tests, not a score that stands in for them.** If the brief says
  "MVP, tests, docs and distribution inside 30 days at N h/week", feasibility is arithmetic:
  `hours_estimate == weeks × N` and `pass == (score >= threshold AND hours_estimate <= 30d × N)`.
  A 0/1 `feasibility_score` that ignores the hours lets a 70-hour build pass a 42-hour budget
  while still looking quantitative. Same for demand: split `direct_count` from `proxy_count`
  and require `direct_count >= 1` for a pass — otherwise upstream traffic in the reference
  implementation's own issue tracker (32 hits for an attribute name) reads as buyer demand,
  and a capability nobody has asked for clears the gate.
- **A gate table that is more generous than its own brief is invisible to a verifier that
  recomputes the same formula it audits.** When the audit finds this, do not edit the frozen
  verifier: add a second one that enforces the strict reading (`hours == weeks × rate`,
  `demand.pass` requires direct demand, the selected pair's combined hours inside the same
  budget, `all_gates_pass` equal to the conjunction of the individual gates), and report both
  gates' verdicts. The strict reading typically zeroes the selection — that is the finding, and
  the report's job is to say which single artefact still fits the budget.

### The unknown-timing trap (the failure this file exists for)

If the incumbent's own announcement date is undocumented — the normal case, since you are
forecasting their behaviour, not reading their roadmap — the lead gate **cannot pass**. Two
wrong turns are available and both look like progress:

- **Backfilling an anchor.** A base rate of n=4 intervals (87, 46, 0, 679 days) has no
  distribution: the median 66.5 is an artefact of one outlier, and `lead_days = 87 − weeks×7`
  is a modelled number wearing a measurement's clothes. If you compute it at all, ship it as
  `{lead_status: "unknown", lead_days_modelled: N, basis: "single dated interval, n=1"}` and
  keep `pass: false`.
- **Tuning the threshold until two rows pass.** That is the same fabrication with a
  parameter instead of a number, and it fails the moment someone recomputes.

Consequence, and it is a deliverable rather than a dead end: the ranking lands **all
informative**, the report says no candidate clears the lead gate, and the recommendation
becomes *prepare, do not announce* — build the enabling slice (interop fix, claim mapping,
conformance disclosure) as optionality, publish code, make no product claim. Say in one line
what would flip it to a commit (a dated incumbent signal, a booked customer, a met deadline).
The inverse risk is worth stating too: a gate set so loose that the ranking is a wish list.

## Priority arithmetic

    priority = p_incumbent_announcement × demand × feasibility / weeks_to_conservative_announcement

- Divide by the **unrounded** weeks value; rounding the divisor moves the priority by more
  than the tolerance the verifier allows.
- `weeks` unknown or <= 0 ⇒ `priority: "N/A"`, never 0 and never a default.
- Direction matters: some analyses discount an incumbent-risk term (`(1 − p)`); pick one
  convention, state it in the document, and make the verifier recompute the same one.
- When the BRIEF itself dictates the direction (`P(incumbent ships) × demand × feasibility ÷
  weeks`), do not silently override it and do not silently inherit it: compute both orderings,
  publish them side by side in one table, label which one the brief specified, and say what the
  inversion changes (it moves the ranking toward the capabilities the incumbent is least likely
  to ship — usually the point of a lead play). A formula that rewards racing into the
  incumbent's most probable next move is a property of the brief worth naming, once, in a line
  the reader can act on.
- Every ranked row binds to a real forecast row (same probability, same event type).

## Forecast discipline that survives contact with the judge

- Deadline is a computed constant (`forecast_date + 90d`), asserted exactly; an off-by-one
  day makes every row unresolvable.
- `outcome` / `resolved_at` / `brier_score` ship EMPTY until resolution: a filled Brier for
  an unresolved event is the most flattering lie available to a forecaster. The judge
  requires `brier == (p − o)²` when resolved and an empty field when not.
- Each forecast carries >= 2 rival hypotheses and a falsification criterion that a later
  snapshot can settle ("a Wayback capture of <page> showing <string> by <date>"); "if they
  move fast" is not a criterion.
- ACH is a separate artefact from the probabilities: `>= 6` hypotheses × `>= 6` evidence
  items, scored consistent / inconsistent / not-applicable, and the surviving hypothesis is
  named with the ones rejected and why.

## Red team and the kill list

The red team attacks the ranking, not the prose: at least one attack per load-bearing
assumption (base-rate sample size, demand-as-measurement, the scoring objective mixing the
incumbent's probability with your cost, the buyer's willingness to self-host, the slice
being a commodity the reference implementation absorbs, the 10 h/week assumption). Require
an arithmetic audit that recomputes every priority from the row's own inputs, and a
steelman of the opposite strategy (become a supplier to the incumbent rather than a
competitor).

Ship 3 executable kill checks (URL + expected string + date), not feelings, and make
"do nothing" reachable both per candidate and for the whole ranking. Make them a RUNNABLE
gate, not prose in the report: one script, three checks, each printing exactly one of
FIRED / not fired / UNKNOWN with its due date, exiting non-zero when one fires so a weekly
cron surfaces it next to the watch loop. UNKNOWN (rate-limited API, JS-only page) must be a
first-class outcome and never rendered as "not fired" — an unread page is not evidence the
window is open, and a check that cannot be read is the only state a reader must not mistake
for safety. Run it once on the day it is written and paste the literal output: a kill script
that has never fired has otherwise proven nothing about its own wiring.

## The report the buyer of this analysis reads

Ten numbered lines: goal; the instrument used; P(incumbent announces, 90 d) with its base
rate; P(you can build it in the budget); each gate result; the lead and what it rests on;
the compliance condition list; first-year cost versus the incumbent path; the hidden
coupling (white-label channel, aggregator moat); the kill conditions. Point every claim at
`signals.csv` / `forecasts.csv` / `candidates.json` / the test log / the watch script, and
have the verifier fail on a missing section so the shape cannot decay.
