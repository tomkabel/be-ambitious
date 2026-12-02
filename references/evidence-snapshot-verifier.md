# Evidence-snapshot verifier for research-derived deliverables

Use when the deliverable is a document or table of facts drawn from a corpus
(research library, paper set, RFC collection, vendor docs) and the user demands
that every figure trace to a source. The goal: an outside verifier that fails
when a number loses its source, and keeps working after the corpus is no longer
on the machine.

## File layout

    <deliverable>/            proposal.md              (the document under contract)
    <deliverable>/rules.json  rule table               (machine-readable facts)
    <deliverable>/evidence.json snapshot               (generated, committed)
    scripts/build-<topic>-evidence.mjs                 (corpus -> snapshot)
    scripts/verify-<topic>-evidence.mjs                (corpus -> drift report)
    tests/<topic>-rules.test.ts                        (the verifier V)

Two artifacts, two audiences: `rules.json` is what feature code consumes,
`evidence.json` is what makes citations auditable offline. The document is
graded as a third artifact by the same test.

## Step 1 - snapshot builder (never hand-copy quotes)

Parse every source file into stable items with ids:

- numbered entries `### N. Title` -> `C<cat>-<NNN>`
- numbered synthesis points `1. **Headline** body` -> `G<cat>-<NN>`
- table rows -> `T<cat>-<NN>`
- a "gaps / not verified" section -> `GAP01`

Each item: `{kind, source, entry|point|row, title, url, text}` where `text` is the
verbatim source text, whitespace-squashed only. `meta.files` holds SHA-256 per
source file; `meta.item_count` must equal the item map size.

Rules:

- The snapshot is a build artifact. Regenerate it; never edit it to make a quote
  match.
- Join a bold headline with its body using a space, not `". "`. Inserted
  punctuation breaks span-the-headline quotes and looks like a typo.
- Trim trailing `[.:]` from headlines and trailing `[),]` from URLs when
  extracting; no more.

## Step 2 - rule table

Fields that earned their place:

    id, domain, metric, value, unit, from, to, status,
    section_confidence, legal_source, citations[], evidence[{ref,quote}],
    applies_to[], note

- `value` is a string (or null) plus `unit` - string comparison keeps the
  verifier trivial and dodges float formatting.
- Status vocabulary: `in_force`, `superseded`, `cancelled`, `planned`,
  `proposal`, `unverified`. Keep superseded periods so historical documents stay
  computable; keep cancelled values explicitly marked or a stale article wins.
- `value: null` REQUIRED when status is `unverified`; the test enforces the pair.
- `section_confidence`: `cited` only when the corpus states act + section;
  otherwise `act_level` and no § number.
- `applies_to` maps a rule to the feature ids in the document, which turns a
  stale feature list into a test failure.

## Step 3 - the verifier

Run it before the artifacts exist: `ENOENT` is the red state. Then build until
green. Assertions that carry the weight:

1. shape: count floor, unique ids, required fields, status enum, `from` present
   for anything not `unverified`.
2. resolution: every citation id exists in the snapshot; every evidence quote is
   a whitespace-squashed substring of that item's text.
3. provenance: item count matches, every file digest is 64 hex chars.
4. anchors: the handful of values the brief calls ground truth, asserted by
   exact string; plus a negative assertion that a cancelled figure never appears
   as `in_force`.
5. document contract: split the markdown on feature headings and require the
   mandatory parts per block (legal basis, UI surface, verifier path, size,
   priority), plus a test path matching `tests/[a-z0-9-]+\.test\.ts`.
6. cross-links: every `applies_to` id exists as a heading; every citation token
   used in the prose resolves; the appendix row for that token carries the same
   URL as the snapshot (`-` when the source has none).
7. stale-claim guard: split the document into sentences and fail any sentence
   that repeats the dangerous figure without a cancelling word.

Generate the appendix citation table from the snapshot with a throwaway script
and paste it in; a hand-written URL list drifts within one revision.

## Step 4 - provenance drift script

Recompute the digests against the live corpus, print `ok`/`DRIFT` per file, list
the rules whose citations live in drifted files, re-check every quote in the raw
source, and exit non-zero on any drift. This is what lets a reader trust a
snapshot they did not build.

## Pitfalls

- The parent's own merge script is the first thing the verifier catches, and it fails on SHAPE before it fails on quotes: a merge that writes the canonical table from a hand-listed column set silently drops a field the contract requires, and then every row fails as `empty field`. Drive the merge from the same column constant the verifier checks and read the first post-merge failure as a schema bug before reading it as a data bug. Fix the builder; never patch the emitted table to satisfy the judge.
- A read that returns only a character count or a path banner is not a read.
  `limit`/`offset` will not fix that shape; open the file inside the code tool
  and print it (`print(open(p).read())`) before citing anything from it, and
  never build a table from an index or summary file when the category file is the
  primary source.
- Keep evidence quotes short (roughly <= 12 words). Long quotes span formatting
  artifacts and fail for reasons unrelated to the fact.
- Contract regexes test the contract, not formatting taste. Match the label word
  case-insensitively (`/priority/i`) rather than one phrasing; a verifier that
  fails on `**Priority P0**` versus `Priority: **P0**` teaches nothing.
- When the matcher itself is buggy (case sensitivity, a duplicated word in the
  pattern), fix the matcher and state which side changed. Never relax a factual
  assertion to reach green.
- A matcher STRICTER than the contract the collectors were given is a matcher
  bug, not a data problem: if the brief said "starts with strong, moderate or
  weak, plus a reason", the guard must prefix-match that vocabulary instead of
  requiring the bare token — the rows are compliant and the checker is wrong.
  Same class: a contract that reads a fenced block must skip the fence's info
  string (````[a-zA-Z]*\n(.*?)```...`); a pattern that stops at the bare fence
  swallows `text` as a body line and fails a correctly written ten-line block.
- If a same-topic draft already exists in the tree, do not overwrite it: diff the
  claims, resolve its citations through the same snapshot, record the conflict in
  the document, and tell the user which version is machine-checked.
- Scope repo lint to the files you touched before claiming a clean tree; check
  whether the baseline was already red in untracked build output.
- Generation-loop QC: before delivering, grep the document for repeated identical
  lines. Long generated assertion lists duplicate silently, and a verifier bullet
  repeated ten times reads as a broken generation run, not as rigor.

## Variant: live-corpus manifests (git repos, APIs, remote hosts)

When the corpus is the user's project inventory instead of a document set, the
same protocol applies with three hardenings:

- Manifest entries carry a location class (local path / remote-host path /
  API-only) and the verifier routes each measurement by class: local `git -C`,
  remote host via ssh with the HOST-side path, GitHub facts via `gh api
  repos/<o>/<r>`. Storing an API-only or remote-host project under a local path
  produces false "missing" verdicts.
- The verifier re-measures and never trusts the manifest's own booleans. Derived
  flags (exists, commit counts) recorded at build time survive later manifest
  path corrections as stale values that mask real state — when you fix a manifest
  entry by hand, recompute its derived flags in the same edit.
- Pin quotes as a triple (source file, needle-in-source, needle-in-report). The
  report needle may be shorter than the source needle because the deliverable
  paraphrases around the quote; whitespace-squash both sides. The report needle
  is what binds the document to the source rather than to the manifest alone.

Red-test coverage: inject several falsity types at once — a fabricated entity, a
mutated count, a mutated quote, a mutated external-state claim (stars,
visibility, URL status) — and then ASSERT that every injected type appears in the
failure list. A red run that fails for any single reason leaves the other guards
unproven.

## Variant: delegated collectors (children fetch, parent freezes and judges)

When the Depth axis needs more primary-source surface than one context can hold,
the evidence stage fans out to read-only research children. Split the verifier in
two and keep both halves out of the children's reach: children produce CLAIMS
plus frozen payloads, the parent owns the digests and the judge.

Collector contract (put it verbatim in every brief):

- One frozen file per fetched source, named by URL slug, opening with
  front-matter keys `source_url, title, fetched_at, retrieval_method,
  http_status` and then the payload VERBATIM — no summarising, no truncation of
  any region the row will quote. Write those keys out as plain words in the
  brief: `delegate_task` rejects a goal containing an angle-bracket placeholder,
  so a brief laid out as a fill-in template (`source_url: <exact URL fetched>`)
  never dispatches at all.
- One `index.json` per shard: `[{url, path, fetched_at, retrieval_method,
  http_status}]`. The URL key is what later binds a claim to its payload.
- Partition the row-id space per child (`S001–S049`, `S050–S099`, `S100–S149`)
  and say the block in the brief. Children cannot see each other, so shared id
  allocation collides and the merge step has to renumber rows that rows already
  cite by id; fixed blocks merge with no reconciliation at all (validate
  `S\d{3}` plus uniqueness and you are done).
- Give each child its own payload DIRECTORY (`raw/<child>/`, `raw/<child>/snapshots/`), not merely exclusive filenames: two children freezing overlapping URLs collide on the same slug, and a child that tidies up what it judges "foreign" deletes a sibling's evidence mid-run. The merged corpus then fails as `snapshot missing`, which reads as a collection gap rather than as a directory-collision bug.
- Rows in a CSV with a closed column set, one short quote (<= ~25 words) copied
  character-for-character from the child's own frozen file, a strength enum with
  a one-clause reason, and a `caveats` field for the alternative interpretation.
- "A new page, repo, subdomain or placeholder package is not proof of a launch"
  — state it, or children promote every artefact to an event.
- Never let a child emit a row for a source it could not freeze; the failure goes
  in its notes file instead.

Parent-side freeze step (run once, after collection):

- Merge shard CSVs into the canonical table, dedupe by id, sort.
- Build `master_index.json` `{url -> [relative path, ...]}` (freshest first)
  and `manifest.json` `{path -> {sha256, source_url, fetched_at}}`. Digests are
  computed HERE and only here; the verifier recomputes them, so any later edit to
  a payload fails as drift. The index maps to a LIST, not one path: the parent's
  own anchors, a child's copy and a later watch snapshot of the same URL are all
  legitimate frozen evidence, and a single-path index silently picks whichever
  the directory walk hit first.
- Accept an absolute path from a child's index and rewrite it relative before
  hashing; a stale kernel cwd otherwise writes an index nobody can resolve.

Child death and re-dispatch (expect it):

- A child that dies mid-run on a provider quota keeps everything it already
  froze. Re-dispatch ONLY the analysis step, telling it explicitly to read the
  frozen files first and fetch nothing already on disk; a re-dispatch that
  restarts collection burns a second budget and produces a second, differently
  sampled corpus. Deciding which step died is cheaper than re-deriving it: read
  the shard directory before re-dispatching.
- The parent owns every number a child would otherwise re-measure. Put the
  measured figures in the brief (per-arm medians, records verified, sizes) and
  forbid re-running that measurement: a child that re-measures produces a
  smaller sample which then competes with the parent's number in the same
  deliverable, and the reader cannot tell which is authoritative. Steer a child
  that starts burning its budget on a measurement the parent already owns.
- When the deliverable summarizes a plan or metrics file a child owns, mirror
  that file's arithmetic (week hours, milestone sums, metric baselines) instead
  of re-deriving your own; two budgets or two sample sizes in one deliverable is
  the first contradiction a reader finds, and it discredits the parts that were
  measured properly.

Verifier assertions that carry this shape:

- every row's URL resolves in the master index, and its quote is a
  whitespace-squashed substring of at least one frozen copy of that URL (report
  every copy checked when it fails);
- every manifest digest is 64 hex and still matches the file on disk;
- `observed_at` is not earlier than the run's own start (a backdated collection
  stamp means the row was not collected this run);
- forecast rows: probability strictly inside (0,1), deadline EXACTLY
  `forecast_date + 90d`, `expected_event_date <= resolution_deadline` (a row
  whose event date sits after its own deadline can only ever resolve as a
  no-event), and `outcome / resolved_at / brier_score` empty — a judge that
  tolerates a filled-in outcome lets a later session claim accuracy it never
  earned;
- ranked rows: recompute `priority` from the row's own inputs and the date delta,
  and require the stated value to match; require the rank order to be descending.
  Pin the direction of every probability: an incumbent-risk term is DISCOUNTED
  (`demand * feasibility * (1 - p) / weeks`), and a draft that multiplies it in
  ranks the most dangerous races highest — rebuild the table rather than inherit
  it. A recompute check passes even when the formula discriminates NOTHING: if
  every ranked row carries the same time denominator, the ordering is invariant to
  it and the urgency term is decorative while still looking quantitative. Count the
  distinct denominator values before presenting the ranking; when they are all equal,
  say so and rank on the remaining terms instead of advertising a sensitivity the
  table does not have. Bind each row to a forecast by `(probability, event_type)` and require the
  row's conservative announce date to equal that forecast's expected date, so a
  ranking cannot race an event no forecast covers;
- document: every citation token resolves, no placeholder words, no claimed
  brier, and identical long lines repeated (the generation-loop tell).

Two ordering rules, both learned the hard way:

- Write the verifier and the freeze script BEFORE dispatching collectors and run
  the verifier once to confirm `ENOENT` red. A judge written after the data
  arrives drifts toward whatever the data happens to contain.
- Parent-side anchors — the handful of ground-truth strings the document is graded
  against — must be fetched by the parent itself and their needles tested against
  the parent's own frozen payload. An anchor inherited from a child's report grades
  the document against an unverified claim.

Mutation selftest for this shape: copy the whole artefact tree to a temp dir, run
one mutation at a time (fabricated id, mutated quote, deadline off by one day,
priority drift, claimed brier), restore the file after each, and require the
expected failure CODE per mutation. Assert codes, not merely a non-zero exit —
a run that fails for one reason has proven only one guard. Resolve every column
by name from the header constant (`COLS.index("resolution_deadline")`), never by
a hardcoded offset: when the header later gains a column the mutation lands in
the wrong field and the selftest reports MISSED, which reads as a broken guard
when it is a broken test.

Treat MISSED as a test bug until proven otherwise. A mutation that targets a row
by an optional state (`status == "selected"`, `outcome == "announced"`) silently
no-ops when no row carries that state — the artefacts are correct and the mutant
fired on nothing. Select the target by a computed predicate (`max(rows, key=priority)`,
first row of a named column) and assert the file actually changed after the
mutation before running the verifier, so a no-op mutant reports as a mutant error
rather than as a guard hole. Expect one round of this: the selftest reporting
3/7 then 7/7 after fixing target selection is the harness maturing, not the
judge improving.

A green run proves the bytes did not change after freezing, not that they were
ever on the site. Re-fetch a small live sample — three is enough: a numeric or
price table, a marketing claim, a release page — and confirm the quoted strings
are still there before the dossier is called verified.

Generate the document's tables and every count in its prose from the verified
CSVs and a measurement function (`len(rd("signals.csv"))`, digests from the
manifest, staleness from the frozen registry payload), then write the document
from that build script. A hand-typed "54 signals, 524 payloads" survives a
re-freeze that adds rows; an interpolated one cannot.

### Repair pass: child rows are candidate citations, not citations

Expect the first parent-side verify run to fail on a third of the rows and treat
that as the design working. Run ONE repair pass, editing only the shard CSVs
(never the canonical table, which the freeze step regenerates, and never an
evidence payload), then re-freeze and re-verify. Classify every failure before
touching it, and fix the data unless the matcher itself is provably wrong:

- **Cited URL does not resolve.** Children cite the page a human would open while
  freezing the machine representation they actually read: a release-tag page
  against `api.github.com/.../releases`, an issue HTML page against `gh api` JSON.
  Refetch the cited page and freeze it as a new payload with its own index entry —
  the citation then stays literally true. Alias to the API JSON only when the JSON
  IS the primary artefact, and record the reason next to the entry.
- **Frozen payload carries a masked host** (`https://***/path`). A secret filter in
  a child's tool chain can redact a host inside the saved bytes, making the
  citation permanently uncitable. Do not re-freeze the same host; go one layer
  down to the artefact that produced the page. Docs built from
  `docs/modules/**/*.adoc` are quotable from `raw.githubusercontent.com/<repo>/
  HEAD/<path>.adoc`; a built `gh-pages` branch carries strings the rendered page
  shows (a `data-version="..."` attribute) when the source branch lags behind.
  Re-quote from the source file, confirm the quote lands, then repoint the row URL.
- **PDF payload.** `pdftotext` it, index the URL to the `.txt`, record the
  conversion in `retrieval_method`, keep the PDF in the manifest so the digest
  still guards it.
- **One URL, two index entries** (`.pdf` plus `.txt`, a page plus its API twin). An
  index built with first-wins semantics silently resolves to the wrong file and
  every quote on that URL fails as "not in source". Make the intended mapping
  explicit before re-freezing.
- **Enum drift** (`medium` where the contract says `moderate`): normalise the shard
  CSV to the contract. That is not relaxing an assertion.
- **Quote too thin** (`RP API v2`, `data-version="3.2.8"`). Replace it with a longer
  verbatim span from the same payload: a release title line, the enclosing
  attribute pair, the Maven `id`/`latestVersion` fragment. Fix the data first; widen
  the guard itself only when the failure mode is genuinely a machine token, and
  widen by LENGTH (about 25 characters counts as adequate however few words it
  holds), never by dropping the substring test.
- **Quote not found although the file plainly contains it.** Print a context window
  around the nearest hit before editing anything. The usual cause is one stray
  punctuation character at the edge of the quote — a leading quote mark copied from
  a JSON fragment whose source has the attribute unquoted — not a wrong file.

Do not "repair" by loosening the verifier, pointing a row at a file that does not
contain its quote, or deleting the row. A dropped row is a lost signal; a rebuilt
payload with an honest citation is a recovered one. Treat any child's report of
"verified / 0 failures" as unverifiable by construction: children are read-only on
the judge, so what they call a pass is their own ad-hoc check — sometimes a
traceback they filed as a verifier bug. Only the parent's run counts.

## Dating the evidence (archive-first, never inferred)

Announcement and base-rate claims need a DATE, and publishers routinely omit one. Use the Wayback CDX API as the dating instrument: `curl -s "http://web.archive.org/cdx/search/cdx?url=<host>&output=json&fl=timestamp,original,statuscode&from=2024&collapse=digest&limit=2000"` lists captures; `https://web.archive.org/web/<ts>id_/<url>` returns one capture's raw body. Bisect a change across two captures (phrase absent at ts1, present at ts2) and report the interval.

- Use the page's own published date when it prints one; otherwise write `date: unknown` and put the capture timestamp in `caveats`. A first capture is an UPPER BOUND on publication, so a hint→announcement interval derived from it is a bound, and must be labelled as one.
- Expect most rows in a blog/registry corpus to be undated. Report the dated fraction beside any "last N days" claim instead of letting the table imply the window was covered — a 78-row corpus with 22 dated rows supports 11 in-window signals, not 78.
- Prefer sources that date themselves: package registry publish timestamps, `crt.sh` `not_before`, git `authored_at`. An archive inference is the fallback, never the anchor.

## Variant: the watch loop is part of the deliverable, so the verifier must run it

A rung-3 "durable control loop" is delivered as a cron script, and a cron script
whose only test is a future real change is unverified on the day it ships. Shape
it so the judge can prove it offline:

- keep the state diff a PURE function of two parsed snapshots, so the selftest
  can feed a synthetic before/after pair with no network;
- expose `--selftest` and make it assert, in a temp dir: the exact expected diff
  kinds, an idempotent re-diff (`diff(new,new) == []`), id continuation past the
  block the collectors used, the written header byte-for-byte, and that appending
  an empty row set changes nothing;
- have the verifier invoke that script as its own assertion (a `E_WATCH_SELFTEST`
  code), never as a comment claiming it works;
- a failed fetch in a live run writes a notes line and emits NO row: the same
  no-fabrication rule that governs children governs the loop.

Run the freeze script and the verifier from the workspace root with an absolute
path; a `cd` inside a batched shell snippet does not carry to the commands after
it, and a verifier invoked from the wrong directory fails as "file not found"
rather than as the real red state.

## Variant: per-item artifact libraries

When the deliverable is one file per corpus item (prompt library, template set,
clause collection) rather than one document plus a rule table, the same protocol
applies with the per-item file contract, group indexes, live-source cross-check
and mutation selftest described in `references/per-item-corpus-extraction.md`.
