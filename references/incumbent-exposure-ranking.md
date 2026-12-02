# Incumbent-exposure ranking: what a completed release costs them, per unit of your budget

Use when the brief is "rank N capabilities by how much their completion would cost the
incumbent", across several incumbents, under a fixed hours-per-week budget. This is
**value accounting**, the inverse of `references/competitive-race-gates.md` (which asks how
to own a capability *before* they announce it); the two share freezing and quote discipline
but not the objective. If the incumbent publishes prices and you must argue you are cheaper,
that is `references/cost-and-pricing-dossier.md` instead.

## The three quantities stay physically apart

Fusing them is how these documents lie. Publish each as its own column:

| column | what it is | what it is not |
|---|---|---|
| `worry_absolute` | dimensionless index of incumbent exposure, orders rows | not EUR, not a forecast |
| `distance_to_finish` | measured on the real tree: branch, HEAD, files present/absent, tests actually run | never fused into worry |
| `exposure_eur_yr` | the displaced value line in EUR/tx or EUR/yr | `unknown` by default (see below) |

    worry_absolute   = surface_leverage * reach_band * irreversibility / counter_move_ease
    worry_normalized = worry_absolute / capacity_tier

`counter_move_ease` **divides**. An easy incumbent defence must discount the exposure;
multiplying it in promotes exactly the capabilities the incumbent can neutralise for free.

Write the anchor text for every 1-5 level once, in the runnable model file, and print the
anchor table in the document — the numbers are never tuned to make a row pass:

- **surface_leverage**: 5 = removes the entry-tier priced plan or primary SKU; 4 = removes a
  named priced SKU or product line with a published unit price; 3 = removes a documented
  capability whose price is not published ("contact us"); 2 = removes an unpriced docs-level
  capability adjacent to a priced line; 1 = adds something they document but do not sell;
  0 = no incumbent surface (internal hygiene of your own artifact).
- **irreversibility**: 5 = the capability IS their category; 4 = a priced plan row whose
  public commitment cannot be retracted; 3 = a documented module they can re-bundle;
  2 = docs-level claim, parity shippable in weeks; 1 = reversible copy/nav change.
- **counter_move_ease** (5 = cheapest): 5 = price cut <20% or a free tier, zero engineering;
  4 = bundle into an existing plan; 3 = commercial terms (minimum commitment, SLA);
  2 = ship a parity feature (weeks of engineering); 1 = needs a legal status (QTSP/QSCD),
  a certification, or an acquisition they do not have.

## Reach is a count, and the count must be evidenceable by the payload you cite

Reach is a **counted artefact of the incumbent's surface** — a price-list row, a plan column,
an install counter, a tender notice, a filing line — never a score. Band it with one published
mapping (`0-1→1, 2-3→2, 4-10→3, 11-50→4, >50→5`) off the raw count, and name the unit in a
`reach_unit` column, because the unit legitimately differs per row.

**The trap:** a row that cites ONE signal cannot claim a count that the second signal supplies.
Writing `reach_n = 2` (two price rows) while citing only the first is an unverifiable number
wearing a citation, and it survives every quote-in-source check because the quote is real and
the count is not. Either give the row one signal per counted item, or set the count to what the
single cited payload shows (usually 1) and let it band lower. State that reach is an ordinal
breadth proxy across heterogeneous units — that limitation belongs in the column, not averaged
away in prose.

## Normalisation: an ordinal ladder, and say what it changes

Divide by a published-scale rung (`5 = ≥10M EUR/yr or ≥1M tx/day`, `4 = 1-10M`, `3 = 0.1-1M`,
`2 = <0.1M or ≤5 FTE with revenue unknown`, `1 = no published scale`), each rung carrying its
source signal and evidence strength. Then publish, in one paragraph:

- it is **not** a revenue ratio, and any rung resting on headcount rather than revenue says so;
- what it changes — name the rows that move and by how many places. An incumbent-exposure
  ranking whose absolute column is dominated by the largest player and whose normalised column
  is not is the point of publishing both. A single ordering is a hidden weighting choice.

## Exposure: unknown by default, executable

`exposure_eur_yr` is computable only when a published unit price AND a counted volume both
exist for that line. A service-wide transaction figure ("~200M/month") is not a per-capability
volume and cannot be attributed; seats-per-plan undisclosed means the aggregate is not
computable. Set `unknown`, quote the value line per unit instead, and make the verifier fail any
row that fills the aggregate without both halves present. One `unknown` column across every row
is a credible finding; twenty plausible annual figures are twenty fabrications.

## The gate: closed vocabulary, fixed order, generated prose

- `evidence_type` is closed: `published_price`, `published_docs`, `published_absence`,
  `tender_notice`, `filing_line`, `install_count`, `partner_listing`, `public_statement` are
  admissible; `intent`, `motive`, `roadmap` are inadmissible **by construction**.
- `incumbent_status` is closed: `announced`, `priced`, `documented_unpriced`,
  `absent_measured`, `unknown`; `unknown` fails.
- Evaluate the checks in a **documented fixed order** (evidence type → status → priced surface →
  reach counted → deliverability) and let the first failure own the reason code. Otherwise a
  legally blocked row exits on "no priced surface" and the prose that explains the block
  contradicts its own table.
- **Generate the document's counts and reasons from the table, never hand-write them.** A
  sentence like "two refused for legal impossibility" typed beside a table that says otherwise
  is a false statement inside a verified document, and no arithmetic check will catch it
  because prose is not a column. Where a number appears in prose, format it from the data.
- Every row — ranked or refused — carries a signal id, a verbatim quote and a `claim_token`: the
  specific string the row actually relies on (`0,109`, `active_installs`, `totalNoticeCount`).
  The token must occur inside the cited quote, so a row cannot cite a real signal that does not
  say what the row needs it to say. This is the check that catches a right-source/wrong-fact row.

## The queue is a schedule, not a sort

Ordering key, applied identically to every row: **worry descending; ties broken by
hours-to-finish ascending, then id lexically.** Then schedule: cumulative hours ÷ weekly budget
= finishing week per row. Two results follow and both belong in the executive read:

- the programme length in weeks, and **how many rows actually finish inside the forecast
  window** (`90/7` weeks). A 20-row queue at 10 h/week is typically 60-70 weeks, so the honest
  answer is often one or two rows inside the window;
- therefore each forecast carries `causal_premise`: `forced_by_release` only when the row's
  finishing week is inside the window, else `observed_regardless` — the forecast predicts the
  incumbent's next move, not your effect on it. Enforce it: a test that fails a
  `forced_by_release` row finishing outside the window makes the honesty executable.

Publish a **reversal table**: the same rows under worry, worry-normalised, and worry-per-hour.
Name every row that moves two or more places. The per-hour column is the standing challenge to
the published order — a weekly-hour budget prices hours, not just exposure — and printing it is
what turns a ranking into a decision rather than an assertion.

## Forecasts bind to the ACH survivor

One forecast per ranked row, of the incumbent's **response**, with the same event class as the
row's surviving ACH hypothesis. Probabilities are not elicited fresh: take the frozen prior
from the same corpus and the same incumbent for the same capability and record it in
`prior_source`, so the number is traceable and later scoreable. `expected_event_date` is derived
— the target's measured median hint-to-announcement interval where one exists, otherwise a
labelled convention — and asserted `<= resolution_deadline`. `outcome`, `resolved_at` and
`brier_score` ship empty; a checker asserts they stay empty.

ACH: six hypotheses for the incumbent's response (price cut / free tier / bundle / parity
feature / contract terms / ignore), scored consistent-inconsistent-NA against the frozen
evidence, one survivor per row, and the survivor must be the cheapest defence consistent with
what the corpus shows the incumbent already does. Where the corpus shows no self-serve move in
fourteen months, "free tier" is inconsistent, not merely costly.

## Verifier checklist for this artifact

Codes, each failing independently: inventory count vs disk (every spec/spec-row/milestone
enumerated, none duplicated); distinct-capability count vs the inventory's mapping; every
computed column recomputed (band, worry, normalisation, capacity tier); quote-in-source and
claim-token-in-quote for **every** row, ranked or refused; gate verdict vs the gate function;
queue order, tie-break, cumulative weeks and window membership; forecast deadline arithmetic,
empty outcomes, prior resolution, `causal_premise`; tree claims re-measured live; document
structure (entry fields, executive-read line count, ordering); refusal list completeness; and
capacity labelled as an assumption.

Three verifier-design rules that this artifact class earns:

1. **Sweep prose, not pasted transcripts**, when asserting "every EUR figure resolves to a
   frozen payload". Strip fenced blocks first. Otherwise pasting the red-team transcript into
   the document injects the naive draft's invented figure and the judge fails on its own
   evidence. Pattern-match amounts in both orders (`€ 2 499` and `2 499 €/yr`) or half the
   document goes unchecked.
2. **A crash is not a red.** Guard every numeric cast; an unparseable cell emits its own code.
3. **Mutate by field, not by text.** Assert the mutation changed the value the checker reads,
   and print observed codes beside expected ones — a no-op mutation reads as a green pass.

## Self-embedding build order

When the document pastes its own verification transcript, the loop is necessarily one build
behind: verify → rebuild to embed → verify the delivered file again, writing that last result
to a separate `verify_green_final.txt`. Say so in the document in one line. A `reproduce.sh`
that regenerates all four artefacts (no-artifacts red, naive-draft behavioural red, green,
mutate) makes the whole record replayable by a stranger, which is the point of the red.

## Distance measured on the tree

Per row: repo, branch, HEAD, files present, files absent, the command actually run and its
literal result. Two traps: a claim inherited from a plan ("tests pass") is not a measurement —
run it or write "not run"; and a repository that **clones empty** is a measured zero (0 commits,
`git rev-parse HEAD` fails, 0 tracked files), not an unmeasured gap. Encode the empty case as its
own assertion so the verifier distinguishes "nothing built yet" from "nobody looked".

## Refusals and the no-candidate statement

Refused rows stay in the table with a closed reason code and a per-row line saying what would
flip the verdict — never a padded rank to reach the requested count. Name the no-candidate test
and its outcome explicitly ("not triggered: N rows cleared the cap" is a finding too). The
largest number in the document is often a refused row (already announced and priced, or legally
impossible): say that in one sentence, because a reader will otherwise read the biggest score
as the biggest opportunity.
