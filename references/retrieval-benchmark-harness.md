# Retrieval / ranking benchmark harness ("run these N models through the same bench and tell me which to wire")

For a request that names embedding and/or rerank model ids from one provider and
asks whether any is worth wiring into a search tool. The deliverable is a gate
result per model — `ESTABLISHED` / `NOT ESTABLISHED`, `WORTH BUILDING` / not —
plus the artifacts that recompute it. "No model clears the gate" is a publishable
outcome; do not tune the gate until something passes.

## 1. Freeze the instrument before running an arm

- Query set on disk with its sha256 and its line count; the harness refuses to run
  when the digest differs from the config. Report the count it measured, never a
  count quoted from the brief.
- Fixed `seed`, `limit` (the reported cut), `pool` (candidate-pool size), `keep`
  (ranks that score). Reuse the values a previous study used so the figures stay
  comparable; a new seed silently makes every comparison invalid.
- Per-arm **copies** of the corpus store, never the live one. State the live
  file's mtime and row count after the run as the not-modified proof.
- Drive the tool's real search path (its own `hybrid_search` / fusion function)
  rather than reimplementing retrieval, and pre-embed the frozen queries through
  the same batcher so the cached query vector is the one search replays.

## 2. Gates, in this order

1. **Coverage / anti-fallback.** Every arm must embed the whole corpus (vector
   count == node count) and the persisted provider column must read exactly
   `<provider>:<model-id>@<base-url>` for every row. A CLI exit code is not this
   proof; the column written by the run itself is.
2. **Mode per query.** Record which path each query took and refuse the number if
   any query degraded to the lexical-only path. A search stage missing its
   provider env or its cached query vector degrades silently and still returns a
   ranking — the mode field is what makes that visible.
3. **Paired ΔMRR against a frozen baseline arm** (per-query reciprocal ranks kept
   in the artifact), bootstrap 95% CI at the study's seed, wins/losses/ties, and
   the hit-rate Wilson intervals. An embedding arm is ESTABLISHED only when the
   ΔMRR CI excludes zero AND the winner's Wilson interval does not overlap the
   baseline's — the interval test alone passes arms whose hit rate is
   indistinguishable.
4. **A distribution-free second reading.** Sign test on the per-query deltas and
   exact McNemar on the top-k hit flips, published beside the bootstrap. The
   bootstrap CI is a reimplementation of the harness's own formula, not an
   independent estimator; the sign/McNemar rows are the independent reading, and
   when they disagree with the CI say so instead of quoting the friendlier one.
5. **Rerank arms against their own pool.** The candidate pool is part of the
   ranking, not an output buffer: fix the pool size, fix which embedding arm
   supplies it, record the pool's own digest per row, and compare pre vs post
   **within** that pool. Cross-study rerank deltas are comparable only when the
   pool arm and size match — say plainly that they do not when they do not.

## 3. Determinism, measured at bench scale

Re-embed the full query set R≥5 times through the arm's own batching, re-run the
search per repeat, and report distinct vector-set count, max |Δ|, MRR spread and
how many queries changed rank. Do not inherit "identical output" from the docs,
and do not extrapolate from a one-element probe: measured this way two of three
models returned 5/5 distinct vector sets (max |Δ| 1.3e-3 / 6.3e-3) while the
third was byte-identical, and a one-element probe had ranked the same three the
other way round. The rank spread is usually small enough not to move a verdict —
the point is that reproducibility is enforced by caching the query vectors, not
assumed.

## 4. Cost

Price from the live catalog per token, and take the measured per-call cost from
the response `usage` (a rerank catalog entry often prices at `0` while the
response carries real cost). Publish a per-stage table with call counts, and a
total that a script recomputes — a total derived in the head is the first number
to be wrong (a hand-tallied call count and the artifact count disagreed in the
same report).

## 5. Reds to capture before fixing anything

- The frozen lexical-only arm, re-run today, with its per-query RRs compared
  against the stored artifact: reproducing it byte-for-byte is what licenses
  calling the instrument stable.
- The resolution gate run against the provider's default listing (every study id
  `missing`) — kept as an artifact and reported as context, not as a gate.
- A harness whose docstring advertises stages it cannot run: `--help` exits 0 with
  empty output. Require usage text before trusting any invocation.
- A stage that ran without its provider env, recorded as a defect on every row.
- A degenerate derived column: a rank of 1 for 100% of queries, including queries
  whose expected item is absent from the candidate list.

## 6. Report + verifier pair

- The verifier parses every figure out of the report TEXT (never a constant in
  the script), recomputes it from the run's raw rows, and compares at the figure's
  own printed precision.
- **Source fidelity:** re-derive each rank from the raw candidate names and the
  raw rerank response, not from the rank field the harness wrote. This is the
  check that catches a ranking helper fed the wrong input type — a helper reading
  `getattr(x, "qualified_name", "")` returns `""` for a plain string, and
  `"" in expected` is true, so it reports rank 1 for every query and the arm
  looks perfect.
- Keep the checks whose subject is the artifact (row counts, provider column,
  recomputed cost) out of the document parser, and count every code that is not
  PASS — including the verifier's own input and parse codes.
- Mutate by field: perturb each parsed figure by one unit in its last printed
  place (and flip each word/boolean), then require exactly the check that reads
  that figure to go non-PASS.
- State the blind spots in the deliverable: the query set is usually
  model-generated, so it is diagnostic and a set favouring dense retrieval yields
  the same self-consistent numbers; and the inherited hit rule may be a
  bidirectional substring test rather than an exact-id match (shared by every arm,
  so it cannot bias a comparison, but a rank of 1 is not proof of retrieval).

## Pitfalls

- **Fix the class, not the call site.** A ranking bug found in one harness usually
  exists in its sibling: grep for every call passing a list of strings to a helper
  that expects result objects, fix all of them, and add the unit test that pins the
  correct helper for the string case.
- **A pool built without the arm's query vectors is a different ranking.** Serving
  the cached vectors keeps the pool identical to the arm's own top-N; a live
  re-embed makes the pool drift by the provider's own jitter.
- **Slice counts drift between fetches.** Stamp catalog name counts with their
  fetch time and treat them as measured-at-timestamp, never as capacity.
- **Do not let one arm's pool arm be implicit.** Name the arm that supplied the
  pool in every rerank table row; a reader comparing two studies cannot
  reconstruct it otherwise.
