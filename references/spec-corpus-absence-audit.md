# Requirement-absence audit over a specification corpus

For the question "does the tender / RFP / spec / policy corpus contain anything about X?" where X is a
concept the requester believes is specified. The deliverable is a ranked distance ladder plus executed
absence counts — never a summary of what the documents say in general.

## 1. Fix the source hierarchy BEFORE sweeping

Split the corpus into three tiers and label every quote with its tier, because the tiers carry different
weight and conflating them is the classic false positive:

| Tier | What it is | How it may be used |
|---|---|---|
| Binding | The documents that define obligations (technical spec, contract, evaluation criteria, submission form) | May be cited as "required" / "prohibited" |
| Clarifying | Q&A, clarifications, addenda issued through the procurement channel | May be cited as "clarified"; check it overrides a binding clause |
| Informational | The buyer's website, FAQ, press release, marketing page | Never satisfies "the spec requires it" — cite it as "the only place this idea appears, and it is not binding" |

A statement that exists only in the informational tier is the single most likely answer to this query, and
reporting it as if it were a requirement is the failure mode to avoid. Say which tier in the sentence itself.

## 2. Build a bilingual term ladder, then execute it as counts

The concept is usually unnamed in the corpus even when its substance is present. Sweep BOTH the original
language and every official translation, with a ladder from the literal term down to the domain's functional
synonyms:

- literal: the word the requester used, both languages, with inflections (`mõtle|mõtlem|mõtlemis`, `think|thinking`)
- near-synonyms: the pedagogical/technical equivalents (independent, self-directed, scaffold, hint, guidance,
  delegate, ready-made answer, first attempt, socratic, homework, assessed work)
- prohibitions: the negative forms (`ei tohi anda`, `not provide the answer`, `must not reveal`)
- the positive frame that would carry the obligation without naming it ("supports independent learning",
  "student-led practice", "student-initiated")

Then run each pattern as an exact count over the whole corpus and publish the count. **A zero is the finding,
not an error.** `mõtlem* = 0`, `delegeer* = 0`, `vihje = 0`, `think* = 0` in every official translation is a
claim you can defend; "the spec does not really address it" is not.

Sweep sentence-level, not file-level: strip page markers, keep the last heading seen as the clause, and emit
one row per matching sentence with `file, page, clause, matched patterns, text`. Archive the full row set even
when only a handful are reported — it is the evidence that nothing was skipped.

## 3. Report as a distance ladder, not an answer

Rank the nearest points by how close they come to the requester's concept, each with clause, page and a
verbatim quote, and state for each one exactly why it is not the thing:

1. the clause that frames the interaction correctly but is scoping/legal rather than pedagogical (say so)
2. the activity list that implies the behaviour without requiring it
3. the one-noun-phrase purpose statement (no definition, no measurement, no consequence)
4. the measurement machinery that exists while the criterion does not ("the buyer measures X later")
5. the scored criterion in whose area the unclaimed practice would sit
6. the informational-tier sentence that literally says it

End with the contrast: quote the corpus's only actual prohibition of the same grammatical form ("must not
give instructions that…") and show it governs a different subject. That single sentence proves the absence is
real rather than an artefact of the search.

## 4. Turn the absence into a decision

If the mandatory set requires capabilities that are compatible with the missing behaviour and never constrains
it, the absence is an unclaimed scoring lane: state which scored area it falls under, the points at stake, and
that no mandatory clause conflicts. Do not invent a requirement, and do not propose bid text in the same
breath — the finding is the deliverable.

## 5. Verifier V

One script, two check families, both recomputed from the frozen corpus:

- **QUOTE** — every cited sentence must occur verbatim in the named file, and, when a page is claimed, on that
  page. Resolve pages by walking the page markers and remembering the page of the line the quote lands on.
- **ABSENT** — every absence claim re-counted with its exact expected value (usually 0), reported as
  `FAIL:<id>:count-<n>-expected-<expected>` rather than as an assertion error.
- **Mutation** — flip one quoted string and rerun; exactly that quote must go red and nothing else. A mutation
  that leaves the verdict green proves the checks are vacuous.

Pitfalls that cost a run:

- **Page anchors are per-file, not per-document-set.** An official translation of the same contract paginates
  differently from the original, so a page number measured in the source is wrong in the translation (off by a
  page or two, sometimes more). Measure each anchor in the file it is cited from; never copy it across.
  Expect the verifier to catch exactly these, and correct the expectation rather than the file.
- **Heading-level page markers land on the heading's page, not the section body's page.** A criterion heading
  may sit on p.2 while all its scored aspects are on p.3 — cite the heading's page when quoting the heading.
- **A derived sentence register is a cross-check, not the corpus.** A pre-built `requirements.csv` covers only
  sentences carrying obligation markers or numbers, so absence counts must run on the full converted text; use
  the register afterwards to confirm a quote is already a tracked requirement (by id) and to show that no row
  in it covers the concept.
- **The reference-date snapshot is not the live document.** A scraped page carries its own `created:` stamp;
  say so when quoting the informational tier, and never present a scrape as the tender text.
- **Do not restate the deliverable as "nothing found".** Zero matches for the literal term plus five ranked
  near-misses is a precise answer; "the documents do not mention this" alone is indistinguishable from a
  failed search and will be read as one.
