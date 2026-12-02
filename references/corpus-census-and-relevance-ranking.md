# Corpus census + relevance ranking

Use when the ask is "index all of my projects/repos, then tell me which are closest to X" — a
census of artifacts the user owns (local directories, git repos, GitHub accounts) followed by a
ranking against a target product or spec.

## Deliverable shape

```
SPEC.md                  frozen BEFORE any artifact: tag vocabulary, weights, alias rule, raw schema
raw/<corpus>.json        one census per corpus — the parent's table of record
raw/*.pre-<step>         backup of a raw file before a parent repair
build_report.py          generator: writes both documents, types no number by hand
verify_index.py          gate 1 — internal consistency
verify_index_v2.py       gate 2 — re-derivation from the raw source
PROJECT-INDEX.md         the census
RANKED-RELEVANCE.md      formula + ranking + evidence appendix + blind-spot statement
naive/                   the red baseline: a COMPLETE defective draft
```

One child per corpus, each owning one output filename and read-only on the rest. The parent owns
the aggregation, the scoring formula, the repairs and both judges — never a child.

## Step 1 — enumerate from primary sources

| what | command |
|---|---|
| top-level entries | `ls -1A <dir> \| wc -l` (hidden included — state which you used) |
| top-level repos | dirs containing `.git` at depth 1, PLUS `.git` FILES (worktrees) |
| every remote of a repo | `git -C <path> remote -v` |
| every account | `gh api user/orgs --jq '.[].login'`, then `gh repo list <acct> --limit 500 --json ...` per account |
| rename resolution | `gh api repos/<owner>/<name> --jq .full_name` |

**`find -maxdepth 3 -name .git` over-counts.** It sweeps NESTED clones (vendored sources, a
subproject under a parent repo). Define the depth in the report, publish the top-level figure as
the figure of record, and reconcile the gap explicitly instead of averaging the two.

**Record ALL remotes, not just `origin`.** A fork working copy carries `origin` at upstream and a
second remote (`fork`, `github`) at the user's own repo. Origin-only makes the user's own work look
like an unrelated third-party clone, and the same artifact is counted twice.

**Enumerate every account, not just the user.** `gh api user/orgs` — a single-account census
silently misses org-owned repos, which is where transferred products end up.

**`gh api repos/<owner>/<name>` follows the rename redirect** and returns the CURRENT `full_name`,
so a stale remote resolves instead of 404-ing. A genuine 404 means the repo is gone: a dead remote
is NOT a repository — null the repo field, keep the old value in a `<field>_dead` key, and do not
count it as one.

**A local filesystem path containing the owner string is not a remote.** Match only `http(s)://`,
`git@` and `ssh://` URLs against the host, or a container-use path like
`/home/.../repos/github.com/<owner>/<repo>` will be mistaken for one.

## Step 2 — collapse names into artifacts

Key = normalised remote URL; else a known family root; else the path. Publish `names_found` beside
`distinct_projects` for every corpus and overall. Duplicate display names under DISTINCT keys are
different artifacts (a third-party clone and the user's own repo of the same name) — disambiguate
them by owner in human-facing tables, but keep the index `name` cell a raw census name so the judge
can resolve it.

Name a merged project after the repo basename, not after whichever worktree was scanned first, or
the ranking shows a variant name for the whole project.

## Step 3 — parent repair with provenance

The parent re-measures and corrects a child's field from primary evidence. Every corrected entry
gets `_parent_repair = {field, was, now, reason, resolved_via}` and a `.pre-<step>` backup of the
raw file. The correction is then auditable and the report prints a before/after table. Record the
reason accurately — a reason string that describes a different case than the one it fired on is a
lie inside the provenance trail.

## Step 4 — freeze the spec before artifacts

Closed tag vocabulary, pillar weights, alias rule, raw schema, and the judge's own blind spot. Never
edit after the artifacts exist.

## Step 5 — the generator writes both documents

No number is hand-typed; the generator computes the machine-readable lines the judge reads:
`<!-- counts: <corpus> names_found=N distinct_projects=N -->` and `<!-- weights: <pillar>=<w> ... -->`.
This is what makes "recompute every quoted number" possible at all, and it makes the refresh loop
real: re-run repair → enumerate → generate → both gates.

## Step 6 — two gates, not one

**Gate 1 — internal consistency.** Coverage (every raw project indexed, no fabricated row, unique
ids), counts recomputed, local paths exist, owned repos resolve against the live account, tags in
the closed vocabulary and every tag evidenced, weights match the spec, every score recomputed,
required sections present, required disclosures present.

**Gate 2 — source fidelity.** Re-derive every coverage cell from the raw tags through the published
mapping, recompute the score, and assert candidate-set completeness both ways.

WHY two: gate 1 recomputes the SAME formula the document uses, so a generously-set coverage vector
and its arithmetically correct score agree with each other and gate 1 stays green. Gate 2 is the
only one that checks the table against the primary source.

## Step 7 — the rung-3 refresh loop

`refresh.py --detect` reads only and writes snapshots + findings; `--apply` runs the repair →
enumerate → generate → gates pipeline. An automated loop that rewrites the raw census by default is
an unattended editor, so detection is the default and mutation is opt-in.

**Drift means NEW information, not known state.** A detector that re-reports the dead remotes already
recorded in the raw file fires on every run and trains the user to ignore it. Skip an entry whose
recorded status already says dead; report only a change against the last snapshot.

**A watchdog that always exits 0 cannot distinguish silent from broken.** If the monitor prints
nothing when clean and exits 0 either way, a crashed or uninstalled job looks identical to a healthy
one. The daily snapshot under `state/` is the liveness evidence — say so in the handover, and check
snapshot freshness before trusting "no findings".

**Backtest against the preserved pre-repair snapshots, and expect the backtest to dispute the
session's own numbers.** Re-run each detector on the historical file and assert it finds the incident;
then assert silence on the repaired file. Assert the historical-state count, not the count you
reported while repairing — a headline that mixed states (a repo identified only AFTER the parent
repair) will overstate the dead-remote total, and the backtest is what catches it.

## Pitfalls that cost real time

- **The markdown separator row parses as data.** Filter rows where every cell is made of `-:` chars,
  or require the rank cell to be an integer.
- **A mutation must be case-insensitive when the check reads `.lower()`.** A case-sensitive text
  replace leaves a capitalised occurrence intact, so the check still passes and the mutation proves
  nothing — it changed the text but not the field the check reads.
- **A mutation that writes the value the model already computes is vacuous.** Target a row where the
  field actually moves (a coverage cell that is currently `0.0`), not row 0 by default.
- **Count every non-PASS code in the verdict**, including input-class codes — a judge that mints
  `E00_...` and then filters on a `FAIL:` prefix reports PASS for its own unreadable fixture.
- **A permanently-emitted gap code makes the verdict unachievable** — turn each gap into a
  disclosure requirement (see SKILL.md rule 3).

## Ranking notes

- Derive the pillars from the target description. Any capability the target names but the frozen
  pillar set omits gets its own sensitivity column; the frozen formula stays byte-identical and both
  orderings ship. A project that moves sharply between the two readings is one the frozen formula
  under-scores by construction.
- Publish the unweighted mean beside the weighted score — the second reading is the answer to the
  judge's stated blind spot, not decoration.
- State the tag → coverage mapping and use `max` over a project's tags. Drop any tag whose evidence
  string is empty rather than scoring it.
- Publish pillar coverage across the whole corpus (how many projects carry each pillar). That table,
  not the ranking, is the strategic read: the thinnest pillars are what the target must build rather
  than assemble from existing work.
