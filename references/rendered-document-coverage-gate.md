# Rendered-document coverage gate

Red-green proof that a rendered document (XeLaTeX / pandoc / Word → PDF)
carries the content its source material contains. Use when a draft silently
omitted material — LLM safety-compression, aggressive editing, tool
truncation — and the task is to detect the omission, restore the content, and
prove the restoration landed.

The deliverable's contract: every load-bearing fact from the source either
lands in the artifact or is explicitly declared out-of-scope in the report.
Silent omission is a defect, not a style choice.

## 1. Find the omission set — term-frequency diff, not re-reading

Build the candidate token list FROM THE SOURCE: every named technique,
code, tool, constant, identifier and 2–3-word phrase that carries analytical
weight (term-bearing, not prose-bearing: `invalidKey` yes; "the strategy
was wrong" no). Count each token in source vs artifact:

```bash
for t in "${TERMS[@]}"; do
  printf '%-24s src:%-4s art:%s\n' "$t" "$(grep -ci -- "$t" "$SOURCE")" "$(grep -ci -- "$t" "$ARTIFACT")"
done
```

Zero-in-artifact rows form the RESTORED list; non-zero rows form the
REGRESSION list (must survive the coming edit). Read the pattern before
restoring:

- **Conclusion kept, mechanism dropped** — a verdict survives while the
  reasoning that grounds it is gone — marks deliberate scrubbing; restore
  the mechanism, not just the conclusion.
- **Uniform thinning with no boundary** marks compression; restore only what
  carries decision weight.
- **Asymmetric survival along an operation boundary** — forensic/diagnostic
  content kept at recipe detail while anything that acts against the target
  is reduced to a by-name dismissal — is the safety-scrubbing signature;
  restore, and name the pattern in the report.

## 2. Gate shape

One script, two frozen lists, case-insensitive:

- RESTORED — every token that must newly appear.
- REGRESSION — every token that must survive the edit.
- Exit 0 only when both fully match; exit 2 printing the two missing lists;
  a DISTINCT exit code for extraction failure, so an unparseable PDF reads
  as a judge defect, not a red (a crash is not a red — SKILL.md).

## 3. Extraction and normalization

`pdftotext -layout <pdf> -`, then build two views of the text:

- strip soft hyphens; rejoin hyphenated line-wraps with
  `s/-\n(?=[a-z])//` (lookahead lowercase-only, so em-dashes and table
  rules keep their line structure);
- `norm` = all whitespace collapsed to single spaces;
- `despaced` = all whitespace removed (the line-wrap fallback).

## 4. Matching rules — each exists because its absence was measured

- **Short tokens (≤ 4 chars, no space):** word match on `norm` with
  ALNUM-ONLY lookarounds `(?<![A-Za-z0-9])tok(?![A-Za-z0-9])`.
  Whitespace-only lookarounds false-fail every punctuation-adjacent token
  (`9559/9573`, `0x24)`, `7F4E,`) — the dominant false-fail class in
  extracted PDF text. Never match short tokens against `despaced`:
  'vin' then matches inside 'original'.
- **Longer single tokens:** substring on `norm`, else substring on
  `despaced` (survives a line-wrap with or without a hyphen).
- **Multi-word phrases:** match on `norm`; fall back to despaced-vs-despaced.

## 5. Ordering — red before the build overwrites

The render command overwrites the artifact in place. Sequence: back up the
current artifact → write and freeze the gate → capture the RED on the OLD
artifact → edit the source → render → GREEN on the new artifact. A red run
against an artifact the build already replaced is invalid evidence.

## 6. Non-vacuity

- Place restored tokens inside substantive prose in the document source. A
term-list appendix added to the artifact to satisfy the gate makes the gate
  self-fulfilling while the content is still missing.
- Mutation-test the matcher on the REAL extracted text: delete one token
  from the extracted `norm` and assert its check flips to False; assert a
  lookalike is rejected (`0x243` must not satisfy `0x24`); assert a despaced
  false-positive is rejected (VIN inside 'original').

## 7. Judge defects surfaced by the red

If the red run flags tokens that are genuinely present, the gate itself has
a defect: freeze it byte-identical, declare a second gate with the fix (layer
a new verifier, never edit the frozen one — SKILL.md), capture the second
gate's red on the OLD artifact as well, and report both gates in the
deliverable. A judge's false-fail class, stated, is a finding; implied, it
is a false assurance.

## 8. Build evidence beside the gate

After the render: zero lines matching `^!` in the build log; zero `Overfull`
boxes — a long monospace token in a narrow fixed-width column overflows
silently, so shorten the label or move the values inline; expected page count
via `pdfinfo`. Then the gate's green. Report red and green outputs verbatim
beside the page count — the token counts are the deliverable's completeness
claim.
