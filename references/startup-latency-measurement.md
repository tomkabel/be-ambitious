# Measuring startup latency, and proving a fix

For "X takes so long to start / boot / open". The defect is not a wrong answer, it is a number — so
the discipline is measurement discipline, not log-reading. Companion: `scripts/pty-startup-probe.py`.

## 1. Build the timing harness first (a profile is not a verdict)

Two instruments, different jobs:

- **Wall clock, phase by phase** — the verdict. Wrap the functions at each phase boundary
  (`import`, construct, remote call, render) in a decorator that logs `time.perf_counter()`
  deltas, then read the ordered marks: `bootstrap 0.65 | main import 0.23 | cli import 1.53 |
  session RPC 1.31 | banner 0.64 | first paint 0.60`.
- **`cProfile` / `-X importtime`** — the *structure* only (which subtree dominates). Use it to
  find the suspect, then measure that suspect on the wall clock. **Profiler output inflates
  CPU-bound threads several-fold**: a profile can report "5 s in a thread bootstrap" over a 2 s
  run, because it is charging the profiler to your code. Never quote a profiler's seconds as the
  cost.

For an **interactive** CLI/TUI measure through a **pty**, not a pipe — prompt libraries render
differently or refuse on a non-tty, so `communicate()` measures the wrong thing or hangs. Run
`scripts/pty-startup-probe.py`.

## 2. Attribute every phase to the critical path or the background

This step decides whether a "fix" is a fix. A process has a critical path (work the user waits
for) and background work (daemon threads, prefetches, warmers) that does not extend
time-to-first-output. Deleting a second of CPU on a daemon thread moves nothing a user can feel.

Decompose the total into named phases with timestamps, and for each elimination state which phase
it lands in. Quote the phase split, not a single number. Common shape for a CLI boot (order, not
amounts):

    interpreter + imports   (bootstrap module, prompt library, app modules)
    object construction     (config, provider/credential resolution, session claim)
    remote call             (a daemon/RPC handshake the banner waits on)
    render                  (first paint)
    maintenance             (session lease, advisories, tips)

If the dominant phase is a *local* round trip (a row insert, a lockfile probe) costing hundreds of
milliseconds, that is the anomaly to attack — not the import graph.

## 3. Find redundant work with per-call counters

Wrap the suspects and count calls and total time. Redundant recomputation shows up as a call count
far above the number of distinct inputs:

    load_pool         n=157   total=0.851s
    _load_auth_store  n=532   total=0.455s
    yaml.safe_load    n=992   total=1.53s   (a few hundred distinct documents)

Bucket by *input identity*, not by call site, when the same document is parsed repeatedly — that
is what tells you what the cache key has to be.

## 4. Cache soundness (before you memoise a probe)

Four rules, each of which has bitten:

- **Grep the test tree for what the probe's answer depends on, first.** A probe whose result is a
  function of several inputs (a lockfile, a manifest, a marker file, a pyvenv marker) cannot be
  cached on one of them; the suite that pins the others will falsify the cache — correctly. A
  probe documented as side-effect-free must stay side-effect-free: writing a cache file into the
  data root during a *read* probe violates that contract and a guard test will catch it.
- **Only cache a POSITIVE verdict.** A cached negative across a repair that did not move the
  cached input re-triggers the very loop the repair exists to end.
- **Hand back an independent copy.** A cache of mutable structures (a parsed dict, a parsed YAML
  document) that returns the shared object leaks one caller's in-place edit into the next reader.
  Measure the copy before assuming it erases the win: `deepcopy` of a small dict is about the cost
  of `json.loads` of the same text, so replacing read+parse with copy still removes the I/O — which
  is where the time actually was (~855 us/call under contention vs ~54 us copy).
- **Prefer a content-addressed key** (hash/text of the document) over an mtime key: no
  invalidation to get wrong, no coarse-mtime hazard, and a changed file yields changed text.
  `lru_cache` also gives the right error behaviour for free — a raising call is not memoised, so a
  malformed document keeps re-parsing and keeps raising.

## 5. Prove a failure is pre-existing; do not reason about it

Your change lands in a tree that may already be red. Attribute by experiment:

    git stash push -- <exactly the files you changed>
    scripts/run_tests.sh <the same files>
    git stash pop

Diff the failure **sets**, not the counts. Reading a traceback and deciding "that is not mine" is
how you ship a regression you caused, or report one you did not. Run the check as the sole
command in a pipeline, or the reported exit status is the pager's, not the runner's.

## 6. Report honestly

- **Compare the effect to the spread.** Five runs of a 7 s startup can span 6.5–8.3 s; a 0.6 s
  "improvement" measured inside that spread is not evidence. Quote median and range, and say when
  they overlap.
- **Say which savings were on the critical path and which were background**, and therefore which
  moved the wall clock.
- **A falsified fix is a finding.** "I measured the RPC at 1.5 ms warm, so the 0.7 s I first saw
  was connection setup, not the RPC — this is not a defect" is a result worth reporting, and stops
  the next session from chasing it.
- **An unsound fix you reverted is also a finding.** Report the measurement that falsified it, not
  just the abandoned patch.
- **Do not cite a count from the brief.** Re-measure it; counts stated in a plan or task file are
  stale by execution time.
