# Media-corpus claim audit: "prove the institution knowingly did it"

Use when the material is a broadcast/press transcript corpus and the ask is an
accusation about an institution's conduct — knowingly refused, willfully delayed,
profited from harm, used the harm for attention. The deliverable is a gated claim
set with posterior odds, not rhetoric, and its credibility rests on the corpus
being frozen, the detector being measured, and the unsupportable theses failing
their own gate in public.

## Step 1 — acquire and freeze the corpus

- Subtitle harness per programme: `links.txt` of episode URLs + `get-subs.sh`
  running `yt-dlp --skip-download --write-subs --write-auto-subs --batch-file
  links.txt --download-archive subs/.archive`, output template carrying upload
  date + episode id so filenames sort chronologically. The script's own trailing
  check (one `.vtt` per link id) is the coverage measurement — run it and REPORT
  the gap (`N links, M vtt, K missing`) instead of implying full coverage.
- Freeze with per-file SHA-256 in a manifest and never write into `subs/`
  afterwards; the digest is what makes every later quote-checkable.
- Record the slice that changes claim strength: auto-generated ASR vs
  human-written subs (`*.und.vtt` vs `*.et.vtt`), language, word count, episode
  count, and the first/last episode date per programme.
- The user's own tree is the corpus of record: `~/Videos/<program>/subs/`,
  `links.txt`, `get-subs.sh`, plus a detector work dir (`work/fraud/` or
  `fraud/`) holding `segments.jsonl|csv`, `run.log`, a keyword `judge.txt`, and
  `rejected.jsonl`. Read the detector's own logs before re-measuring anything.

### Source acquisition routes (Estonian broadcast; probe every URL before counting it)

`yt-dlp` covers the ERR video platform but not the radio site or the archive's
audio browse pages. Probe EVERY candidate with
`yt-dlp --list-subs --skip-download "<url>"` (plus `-F`) and record the probe
result — an unsupported URL is a recorded gap, not a silent omission:

- `jupiter.err.ee/<digits>/<slug>` (also `jupiterpluss.err.ee`,
  `lasteekraan.err.ee`): supported. TV programmes carry an `und` subtitle track;
  radio shows and podcasts on the same host carry NO subtitle track (`ext=m4a`)
  and must take the ASR route.
- `arhiiv.err.ee/video/vaata/<id>`: supported.
  `arhiiv.err.ee/audio/vaata/<slug>` and `eestiraadio.err.ee/**`: NOT supported
  ("Unsupported URL") — resolve the audio through the archive's own content API:

      curl -s -A "Mozilla/5.0" "https://arhiiv.err.ee/api/v1/content/audio/<slug>" > a.json
      # .media.src.hls -> //vod.err.ee/hls/arhiiv/AUDIO/<id>.m4a/master.m3u8
      yt-dlp -f bestaudio "https://vod.err.ee/hls/.../master.m3u8"    # 128k audio-only

- ERR's own pages are client-rendered: grepping the HTML for media URLs finds
  nothing, and the id-based `services.err.ee` endpoints do not serve every
  content id (404 on a radio id the archive API serves fine). Go to the API the
  extractor itself uses — `ERRJupiter`:
  `services.err.ee/api/v2/vodContent/getContentPageData`; `ERRArhiiv`:
  `arhiiv.err.ee/api/v1/content/{video|audio}/<id>`.
- Constrain discovery to broadcaster domains and named outlets: general web
  search on this topic returns polluted results — discard any hit that does not
  resolve to a broadcaster or publisher page. Record `url, programme,
  broadcaster, date, speaker, route, probe_result, subs_lang, media_sha256` per
  candidate, and keep out-of-window items in a separate PRE-WINDOW stratum that
  cannot vote beside in-window rows.
- A bylined opinion piece BY an employee of the actor is that actor's own
  document (`documentary` provenance); a broadcast turn is `broadcast`; a news
  item ABOUT the actor carries no knowledge or intent claim at all. Attribute
  speakers via ASR diarization plus an explicit naming by the host, mark a
  merely probable attribution as such, and do not count it as an in-person turn.

## Step 2 — the detector is an instrument, not an oracle

Segment tables produced by an LLM triage pass are DETECTOR OUTPUT, not facts.
"254 fraud segments" is a label count until re-validated. Re-run triage with:

- a second detector from a DIFFERENT model family (verify the model id resolves
  at run time — a 404 means wrong id, a 402/429-with-balance means the account
  has no credit, not that the key was refused), plus the lexical keyword regex
  already in the triage script as the cheap baseline;
- a stratified sample that OVER-SAMPLES detector-A negatives (case-control by
  construction) and a prior correction for that sampling when counts are
  converted to rates;
- joint estimation of both detectors' sensitivity and specificity with no gold
  standard (latent class / Hui-Walter) rather than assuming either is correct;
- the detector's own flagged-but-unmatched windows (a keyword `judge.txt` of
  no-keyword windows) as an explicit RECALL test, and its low-confidence rows
  (0.3–0.6) as a reported measurement-error band.

Keep the triage pass resumable (`results/<episode>.json` skipped if present) and
report the run log's episode count against the corpus episode count — an
inherited "all episodes scanned" claim is the first thing the verifier breaks.

Re-running a detector spends provider credit: that is a money-spending step and
halts for the user's confirmation before it runs.

## Step 3 — evidence table

One row per evidence item:

    id, source_path, sha256, verbatim_quote, evidence_type, provenance_class,
    actor, date

- `evidence_type` from a CLOSED vocabulary: `mens_rea | act | policy_preference
  | latency | motive | effect`. The gate reads this field, so an item with the
  wrong type can never vote on a thesis it cannot bear on.
- `provenance_class` separates an actor's OWN document (a trade body's
  submission, a statute's drafting note, a company filing) from a media
  statement about the actor. Only the first class can carry a knowledge or
  intent claim; media statements about communication posture.
- Quote verbatim in the source language and let the verifier re-check every span
  as a whitespace-squashed substring of the frozen file. Coding is done on the
  original-language text; translations are derivative.

Media corpora are thin exactly where intent claims need weight: measure the
actor's own-voice base rate before modelling anything ("how many humans
identifying as employees of the institution appear at all, in how many
programmes") and print that base beside every attention/marketing thesis. A base
of two speakers across two programmes cannot support a marketing-capture claim
no matter how the likelihood is set.

## Step 4 — measurements that make the theses testable

- **Attention / airtime thesis:** model segment count as a Poisson-Gamma rate
  over broadcast hours or episodes with episode-level partial pooling (segments
  cluster hard — a handful of episodes carry most items). Report the rate with
  its credible interval, never the raw item count.
- **Cross-programme comparison:** restrict to the COMMON date window. Corpora
  with different coverage windows make raw counts incomparable, and the window
  restriction is a finding to state, not an implementation detail.
- **Latency thesis ("slow on purpose"):** model time-to-adoption per actor per
  measure against the statutory/peer reference date, with right-censoring — a
  measure still not adopted at the observation end is a censored observation,
  not a missing value.
- **Knowledge thesis:** an actor quoting the same harm statistics its regulator
  publishes is evidence of awareness; an actor's own submission asking for a
  liability carve-out or for a duty to remain voluntary is the strongest form of
  it. That is where "knowingly and willfully" is actually anchored — the
  documentary record, not the interview.

## Step 5 — hypotheses, likelihood ratios, gate

- Rival accounts, all present in the LR table: `H1` aware-and-refusing,
  `H2` inertia/capacity gap, `H3` rights-not-obligations advocacy (the actor
  prefers voluntary measures and says so), `H4` attention/marketing capture,
  `H0` adequate good-faith response. Overlapping predictions are the point: show
  where the evidence does NOT separate two accounts instead of picking the
  flattering one.
- File: `lr_table.csv`, one row per (evidence item × hypothesis pair), each LR
  recomputed by the verifier from `evidence.jsonl` so a hand-typed LR fails.
- Prior-sensitivity sweep across the plausible prior range, reported as a curve,
  not a chosen point.
- Verdict rule, encoded so it cannot be talked around: a thesis may be marked
  `SUPPORTED` only when its REQUIRED `evidence_type` matches, its recomputed
  Bayes factor clears the stated threshold, and at least one item has
  independent documentary provenance. Otherwise `ABSTAIN` / `NOT SUPPORTED` —
  with the measured Bayes factor that the missing measurement would buy
  (value-of-information), so a motive claim names the filing that would settle
  it instead of shipping as a hedge.

## Step 6 — the three gates, red before green

    scripts/verify_corpus.py     quotes in frozen corpora, digests, counts recomputed
    scripts/verify_inference.py  posteriors/BFs recomputed from lr_table + priors by
                                 three independent methods (grid, conjugate, seeded MC),
                                 prior sweep present, `--mutate` flips one quote byte and
                                 one LR and MUST fail
    scripts/verify_claims.py     the abstention gate: evidence_type match + BF + provenance

Red is available in-tree: the pre-existing analysis (a detector segment file, a
findings draft, an earlier audit of the same footage) quotes segments with no
digest manifest and no likelihood provenance, so the gate fails on it by
construction. Capture that failure, declare the gates write-protected, then build
the new artefact to green.

A verifier that recomputes the same formula it audits cannot see a defective
formula — name that limitation in the brief itself and put the alternative
ordering (or the strict gate table) beside the primary one.

## Step 7 — honesty contract in the deliverable

- Report posterior odds with intervals; never the word "proof".
- State plainly which of the user's theses survive the gate and which do not, in
  the first paragraph, not in a caveat section.
- Reuse a prior in-tree artefact as a candidate list only: its codebook, its
  inter-coder kappa, its voice-attribution check and its verified quotes are
  recyclable evidence; its verdicts are not. Two-coder kappa (>= 0.76 across a
  closed variable set) plus a latent-class adjustment is the proxy judge for the
  coding layer; declare `K=1`.
- Write the language variants from the SAME frozen table and let the verifier
  check numeric equality across them, so translations cannot drift.

## Step 8 — extending a frozen claim set (delta audit)

When the ask is "does more media change the verdict", the deliverable is a delta
and its two codings, not a second report:

- Freeze first: run the existing gates and record their output verbatim, then
  take the digest of every frozen artefact (evidence tables, posteriors, both
  language reports, the corpora) and re-diff it at the end. New rows go to a NEW
  file (`evidence_media.jsonl`) with ids and cluster ids that cannot collide
  with the frozen ones.
- Pre-register the per-thesis expectation and the K table (the K-analysis rule
  in SKILL.md rule 4) BEFORE collecting, and type every new item from the closed
  vocabulary without relabelling: a media statement about posture is `act` or
  `policy_preference`, so the theses needing `mens_rea` or `motive` fail their
  gate and stay failed. Put that in the first paragraph.
- Recompute the delta in a NEW script that reads frozen + new rows; never re-run
  the existing pipeline, which typically rewrites its own inputs and outputs in
  place and would destroy the baseline. Write into a separate output dir and
  generate both language variants from one frozen table so the verifier can
  assert numeric equality across them.
- Instrument the ASR layer: transcribe at least one item that also has a
  subtitle track and report the word-error rate between the two renders as the
  measurement-error band on every quote taken from audio. Two ASR systems
  agreeing is not ground truth — say so.
- Separate a dated PROMISE from an ADOPTION in the latency table: an on-air
  promise with a date is a forecast row, a promise without one is censored, and
  an undated claim is never an adoption date.
- Report the in-person base rate the new material changes or fails to change
  (actor-identified turns per broadcast hour, versus the frozen figure) before
  any attention narrative.

## Pitfalls

- Check what the inference script writes before re-running anything: a pipeline
  that rewrites its own inputs and outputs in place will replace the baseline a
  delta audit was supposed to compare against. Point re-runs at a copy or a
  separate output root.
- When every verifier fails at once with an import error, suspect the
  interpreter before the repo: run the suite with the interpreter the contract
  pins, since a shell default may resolve to a different, stripped python.
- Never re-derive a verdict from the transcript when the primary documents are in
  the tree; the transcript shows posture, the filing shows knowledge.
- A detector's own `confidence` field is not a calibrated probability; it is an
  ordinal hint until mapped against the second detector.
- Do not let a segment table's field values (`category`, `relevance`, `orgs`)
  become the sampling frame: nested items in one episode are pseudo-replicates,
  so episode-level pooling comes first and item-level figures are reported
  beside it.
- Counts in the plan file are stale by execution time — measure on the live
  corpus and correct the deliverable to the measured value.
