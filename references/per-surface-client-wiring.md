# Per-surface client wiring ("every configured client must run THIS build")

For a locally built server/tool consumed by several AI coding harnesses, where a
fork has fixed a bug but the clients may still be reaching the archived upstream
package, a sibling worktree's build, or a stale local build. Each client config
is a SURFACE: one probe proves one path, and a green parse proves the path, not
the artifact behind it.

## The defect this catches

A config whose target string is correct can still run buggy code, and it is the
cheapest defect to miss:

- **Stale build.** `dist/` compiled before the fix; every client wired to the
  right path, every client running pre-fix code. Live proof looks like a process
  whose command line names the correct file and whose `lstart` precedes that
  file's mtime.
- **Published-route drift.** `npx <pkg>@latest` silently resolves to the upstream
  npm tarball of an ARCHIVED upstream repo, not the fork. Confirm the archive
  state from the host API before asserting it.
- **Sibling worktree.** Two git worktrees of the same repo give two valid-looking
  `dist/index.js` paths; only one is the fix.
- **Docs as a surface.** An upgrade that leaves the install docs advertising the
  published route propagates the defect to every new client. Turn that sentence
  into a red test rather than a review note.

## Surface inventory (per-client key locations)

Name each surface in the verifier's own manifest; do not infer it from one file:

| Client | File | Key path | argv shape |
|---|---|---|---|
| Claude Code | `~/.claude.json` | `mcpServers.<name>` | `command` + `args[]` |
| Hermes | `~/.hermes/config.yaml` | block under `mcp_servers:` | `command:` + `- item` list |
| Codex | `~/.codex/config.toml` | `[mcp_servers.<name>]` | `command =` + `args = [...]` |
| Zed | `~/.config/zed/settings.json` | `context_servers.<name>` | `command` + `args[]` |
| Kilo Code | `~/.config/kilo/kilo.json` | `mcp.<name>` | ONE array: `command: [exe, ...args]` |
| Kimi Code | `~/.kimi-code/mcp.json` | `mcpServers.<name>` | `command` + `args[]` |
| pi | `~/.pi/agent/settings.json` | `packages[]` | package dir + an extension file that spawns the build |

Also scan `~/.config/<other-agent>/` and `~/.<agent>/mcp.json` for stragglers: the
user's list is a floor, not the full set.

## Codes

One named code per failure, every code that is not PASS fails the run
(exit non-zero):

- `E00_surface_unreadable` — config present but unparseable (a traceback here is a
  judge defect, not a finding, so catch and report it).
- `E01_target_not_local` — argv does not resolve to this repo's build.
- `E02_build_missing` / `E03_build_stale` / `E04_fix_absent` — the artifact behind
  the path is absent, not a compile of current source, or lacks the fix's own
  tokens.
- `E05_npx_published_route` — argv runs the published package.
- `E06_surface_missing` — no entry for this client at all.
- `E07_extension_missing` — extension-managed client whose bridge file is gone or
  no longer spawns the build.
- `E08_npx_cache_present` — a package-manager cache entry still holds the
  published version; delete it so nothing re-resolves it.
- `E09_spawn_failed` — the wired argv launches but never completes a real protocol
  handshake (e.g. `initialize` + `tools/list` and the expected tool name).

## Checks worth their cost

1. **Parse, then resolve.** Flatten argv and require the repo's build path. Match
   on `npx`+package-name for E05 before the local-path test, or a published route
   that also embeds a path passes.
2. **Prove the build, not the mtime.** Compile `src/` into a temp dir and
   byte-compare against the shipped build; also require the fix's own tokens in
   the compiled bytes. mtime ordering is a proxy and it false-fails the moment an
   unrelated file touches `src/` — keep it as the cheap default beside a `--deep`
   flag that does the compile, and report which one ran. Compile with the project's
   OWN compiler configuration: overriding flags (a doctored `--sourceMap false` is the
   classic) changes the emitted bytes and false-fails an otherwise identical build.
3. **Handshake, then dedupe.** Launch the wired argv, send the real protocol
   frames, and require the expected tool/entrypoint name in the response.
   Deduplicate by argv: six surfaces wired to the same build are ONE fact, and
   the report should say so instead of implying six verifications.
4. **Mutations selftest.** A sibling script writes a fixture home (and, for build
   codes, a fixture repo) with one field changed per case, asserts the expected
   code appears AND the run exits non-zero, asserts the mutated field really
   differs from the control value, and asserts the control fixture stays green —
   otherwise the gate may be unachievable or the checks vacuous.

## Pitfalls

- **Strict-JSON tools refuse JSONC.** Editor/agent configs carry `//` comments and
  trailing commas; a JSON-validating write path rejects the whole file. Edit those
  files with a script (parse-tolerant read, structured write, or a targeted text
  replace for the commented one) rather than hand-patching, and back every config
  up to a timestamped directory outside its own folder (a `.bak` beside an editor
  config may itself be parsed by the editor), then name the backup path in the
  report.
- **Relative package paths resolve against the settings file's directory**, not
  `$HOME` and not the project. A fixture home therefore cannot use the relative
  form at all; point the fixture at an absolute path and let the real-home run
  cover the relative one.
- **A stream probe must read FRAMES, not substrings.** A response split across
  two reads has the marker in one chunk and the payload in the next; buffering
  and splitting on the delimiter (parsing only complete lines) is the difference
  between a real verdict and a false red that names a genuine code.
- **Fixture repos need both `dist/` and `src/`** for build codes, and a stub build
  that never answers is how E09 gets a non-vacuous mutation.
- **Already-running processes ignore your fix.** Clients spawn the server at host
  startup; repointing config and rebuilding leaves live copies untouched, and an
  orphaned copy keeps burning CPU after the source is fixed. Sweep the process
  table for orphans (`ppid` = 1 or the systemd user manager) whose command names
  any of the wired paths, measure `/proc/<pid>/stat` utime+stime before killing,
  and report the drained CPU time as evidence rather than asserting the fix.
- **Docs and configs drift together.** If the checker reads `$HOME`, keep it
  per-machine and generic: no absolute home paths and no user-specific names in
  the script or its manifest, so it can be shared with the repo.
