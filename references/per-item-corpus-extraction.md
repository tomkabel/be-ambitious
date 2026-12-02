# Per-item corpus extraction: one file per corpus item, machine-checked

Use when the deliverable is a library of N items lifted from a corpus into N
named, grouped files — prompts, templates, recipes, clauses, checklists — and
the user expects every item to be complete, correctly filed and copy-pasteable.

The judge is a deterministic script, not a read-through. A verifier that only
checks "the file exists" cannot catch a truncated body or a misfiled item.

## Layout

    <corpus>.md                       the user's file, untouched (corpus of record)
    <library>/README.md               root index: every item, group, measured counts
    <library>/<group>/README.md       group index
    <library>/<group>/NN-slug.md      one file per item
    evidence/<name>-evidence.json     snapshot: corpus digest, per-item body+digest, file digests
    scripts/build-<name>.py           corpus -> library + snapshot (generated)
    scripts/verify-<name>.py          the outside verifier V (self-contained)
    scripts/selftest_<name>.py        proves V is not vacuous

One library root per collection. A second corpus from the same publisher is a
second `<library>/` (own root README, own numbering), never extra files in the
existing one: two collections numbered 1..25 in one namespace collide, and the
existing library doubles as the control that proves the new build did not touch
it.

## Step 1 — pick the primary source

A user-supplied markdown file is often a scrape: bodies flattened onto one line,
brackets escaped (`\[PLACEHOLDER\]`), headings that end a section
indistinguishable from headings that begin one. The primary URL, when known or
guessable, holds the authentic structure.

- Keep the local file as the corpus of record for item order, grouping, titles,
  descriptions and tips — it is what the user pointed at.
- Fetch the live source and extract the same items from it.
- Prove equivalence per item: collapse whitespace on both sides and compare
  token-for-token. Whitespace and line structure are the only acceptable
  divergence; a single differing word is drift and must be reported, not
  silently resolved in either direction.
- Deliver the structured (live) body, and state in the deliverable that the
  bodies are token-identical to the local corpus with structure restored.

When the markdown extractor is the one losing structure, go under it: a
readability extractor flattens fenced code blocks into paragraphs, so the
page's `<pre>` blocks are gone from its output and no line comparison is
possible. `curl -sSL -A "Mozilla/5.0 (X11; Linux x86_64)" <url> -o live.html`,
then regex `<pre[^>]*>(.*?)</pre>`, unescape entities and unwrap `<br>`/`<code>`.
Count the `<pre>` blocks first: a paywalled or truncated response shows fewer
blocks than corpus items, which is the signal to stop and report rather than
compare against a partial page.

## Step 2 — parse without losing items or groups

Parser pitfalls that silently corrupt the library (each one cost a rebuild):

- **Not every heading is an item.** Promotional `###` headings sit in the same
  document. Detect an item by its own marker (e.g. an `N/25` counter, a
  `Copy` button line), not by heading level; skip headings without the marker.
- **Item blocks must stop at the next section header.** If group names are
  setext headings (`Title` + `-----`), a block that runs to the next heading
  swallows the following group header and every later item inherits the first
  group. Compute each block's end as the earlier of "next heading" and "next
  section header".
- **Unescape only documented escapes** (markdown bracket escapes) and record the
  rule in the deliverable; do not "tidy" punctuation or wording.
- **Keep captured spans verbatim.** Reconstructing a body by trimming the
  captured span changes the last token pair (`... now.</task>` vs `... now.
  </task>`) and makes a token-equality check fail on whitespace alone.
- **Count structure on the structured artifact.** Line-based counting
  (fields, steps) on a flattened scrape yields one field and zero steps; count
  on the delivered body, or ship the structured body.

## Step 3 — per-item file contract

Keep each file uniform so the verifier can be generic:

- frontmatter: title, group, index number, source id/URL, corpus digest,
  measured counts (fields, steps, placeholders), tags
- "What it does" — the source's own description, verbatim
- "Fill in these fields" — a table derived from the source's own field labels
  and placeholders; do not invent guidance for each placeholder. Adapt the
  heading to the source's mechanism: a collection with no bracketed
  placeholders and a numbered `When invoked, ask me for:` intake list gets
  "What Claude asks you for", rows taken from that list, and a fidelity note
  saying the fields came from the intake list. Measure the fields on the body
  either way — join numbered-item continuation lines before counting or the
  wrapped second line of a field is silently dropped.
- the body in exactly one fenced block (the verifier counts fences; a second
  block makes the file ambiguous)
- the source's own tip, verbatim
- provenance: collection, author, corpus file + digest, position, and a
  fidelity note naming the normalization applied

No paraphrase anywhere: the item body, description and tip are quoted.

## Step 4 — indexes

- Root index: one row per item (number, title, group, measured counts, link).
- Group index: the items of that group, links relative to the group file.
- The verifier resolves every link and asserts the resolved link set equals the
  item file set exactly — no missing link, no orphan file, no stray markdown.
- A group index's "back to the full index" link resolves into that same set and
  makes the exact-equality check fail on every group. Exclude the parent index
  from the group comparison, or compare against `expected | {parent index}`.

## Step 5 — the outside verifier V

Self-contained: it re-parses the corpus and re-reads the library from disk. It
must not import the builder's parsing code, or a bug in the builder hides in
both halves.

Assertions that carry the weight:

1. corpus shape: item count, contiguous numbering, groups and group sizes
2. corpus digest pinned in the snapshot; drift fails
3. file set equals the expected file set (missing and extra both fail)
4. per item: exactly one fenced block, body token-equal to the corpus body,
   description equal, tip equal, frontmatter fields correct, every placeholder
   present in the body and listed in the fields table
5. indexes: every link resolves, link sets match the file set exactly
6. numbers quoted in the index prose (row counts, ranges, means) are recomputed
   from the source and compared — the index is prose, so it drifts like prose.
   Verify the generated numbers through a delimited block rather than free
   prose (`<!-- facts:begin -->` … `<!-- facts:end -->`, one `| Metric | Value |`
   row each): parse the rows into `label -> value` and compare label by label,
   so a changed definition of a statistic fails one row instead of every
   regex. Keep any sentence the verifier regexes on a single physical line —
   wrapping a line puts the number on the next line and the check reads it as
   drift while the value is right.
7. snapshot: per-item body digests match their own bodies, per-file digests
   match the files on disk, and the verifier's own digest is pinned so
   tampering with the judge is itself a failure. The builder can only pin that
   digest if the verifier already exists, so write the verifier and the
   selftest before the final build, and rebuild after editing either — a
   verifier edited after the build self-reports E012 on a correct tree.

Red-green calibration: run V before the library exists and require FAIL with
the expected codes; then build and require PASS.

## Step 6 — prove the judge is not vacuous

A verifier that passes on everything is worthless. Copy the library into a
temp dir per case, inject one falsity type, require V to fail AND to name that
type's check code, and require an unmutated control copy to pass:

- item file deleted; body rewritten; description rewritten; tip rewritten;
  placeholder row dropped; frontmatter field wrong
- corpus mutated (digest drift); snapshot item body fabricated
- index link pointing at a non-existent file
- the verifier file itself edited
- a second fenced block appended to an item file

Run the mutation cases against copies, never against the delivered tree.

Each mutation must hit the semantic target of the check it claims to prove. A
link mutation that rewrites the link *label* leaves the target intact and is
caught only as a file-digest change, which looks like a pass for the link check
while proving nothing about it: rewrite the `(...)` target. When a case fails,
decide first whether the mutation or the check is wrong.

## Pitfalls

- Do not hand-copy bodies into files; generate them from the corpus so the
  verifier can compare them back.
- Do not let the builder and the verifier share a parser: independence is the
  point.
- Treat a claim in the deliverable's prose as an assertion to verify. "Every
  prompt ships a one-sentence tip" is false the moment one tip runs five
  sentences — measure and restate (e.g. "1–5 sentences, mean 2.8") rather than
  keeping the qualitative claim.
- Regenerate the snapshot; never edit it to make a check pass.
- Report the measured counts, not the counts from the brief or the plan file.