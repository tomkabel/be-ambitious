# Verifying an upgrade of a CLI-installed skill/tool tree

For "upgrade this tool to its latest line" where the tool installs itself into the repo
(`npx skills add …`, a plugin manager, a scaffold). The installer's own health report is not
the judge — it grades its own homework and its manifest is written by the same code that
wrote the tree.

## Freeze the upstream first

Pin the exact commit you are installing from and derive the inventory from it, not from the
installer's output:

```bash
gh api repos/<org>/<repo>/commits/main --jq .sha > pin.txt
gh api "repos/<org>/<repo>/git/trees/main?recursive=1" --jq '[.tree[].path]'
```

Build the frozen inventory from the module descriptors the upstream ships (a `*.toml` per
module naming its skills, a retired-names list, a module version). Store it beside the pin
and treat both as read-only. A module's own descriptor is the authority on which skills it
contains; a directory listing is not.

## The five checks that actually bite

1. **Every declared skill present in every install root.** The tool may install into several
   agent roots; a name present in one and missing in another is a partial install.
2. **Installed bytes equal upstream bytes.** Hash each `SKILL.md` against the frozen copy.
   This is what catches a partial or stale copy — not the manifest's version string.
3. **Retired names absent.** A rename leaves the old name behind and the old skill keeps
   loading.
4. **No unexpected names.** A name in the tree that the inventory does not contain is either
   residue or an installer bug.
5. **Config residue.** The pre-upgrade config keeps keys the new line dropped; an inert key
   still parses, so only a key-level diff finds it.

## Red first, from the real pre-upgrade state

Do not manufacture the red by deleting files. Capture the pre-upgrade tree before touching
anything (`git stash push <paths>` when it is tracked, or a copied snapshot with its own
inventory), then run the verifier against it. A missing-file red proves the symbol is absent,
not that the behaviour was broken — and it tells you nothing about whether the checks fire.

## Prove the judge with a mutation selftest

For each check, mutate one field in a scratch copy and assert the check's code changes.
Mutation by field, not by text: a text replace aimed at a section can land on an unrelated
entry and stay green. Assert the mutated file differs in the exact field the check reads, and
print the code observed beside the code expected.

## Pitfalls

- **The installer's manifest is not evidence.** Its version, its file list and its "healthy"
  flag all come from the installer. Diff bytes instead.
- **A duplicate-skill report is usually correct to ignore.** The same skill installed into N
  agent roots is reported as N duplicates; removing the copies breaks every agent but one.
- **A "stale" shared-script warning is real and separate.** The line's own scripts may need
  replacing even when the skills are current — check the script directory's mtime against the
  pin, not against the skills.
- **A concurrent writer invalidates the baseline.** If a second session installs into the same
  tree mid-task, your pre-change snapshot is not the pre-change state. Check timestamps and
  the process table before attributing changes to yourself.
- **Config answers written for the installer are transient.** A setup step that consumes an
  answers file leaves it behind or deletes it; verify the resolved config, not the answers
  file's existence.
