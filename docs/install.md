# Install be-ambitious

Choose one route per agent. Use the [GitHub quick start](../README.md#quick-start) once the default branch contains [the packaged skill](../skills/be-ambitious/SKILL.md). For an unmerged change or a specific revision, use a reviewed checkout. The skill needs no build step, Python environment or Pi extension.

## From a checkout

Run the examples in a POSIX shell on Linux, macOS or WSL. From the root of this checkout, save its absolute path in the current shell.

```sh
source_dir="$PWD"
test -f "$source_dir/skills/be-ambitious/SKILL.md"
```

If the check fails, verify your branch and directory. For manual copies, first check that the destination is unused. The commands use a new directory so an existing skill is left alone.

### Claude Code

For a single session, run `claude --plugin-dir "$source_dir/skills"`. To register the checkout for your user instead, keep the folder in place and run these commands.

```sh
claude plugin marketplace add "$source_dir"
claude plugin install be-ambitious@be-ambitious
claude plugin list
```

Look for one enabled `be-ambitious@be-ambitious`. In a new chat use `/be-ambitious:be-ambitious`. The first name is the plugin and the second is the skill.

### Codex

In the same shell, change to the **project where you want to use the skill**. With npm and Node.js 22.20.0 or later, run the pinned installer against the skill directory.

```sh
npx skills@1.11.0 add "$source_dir/skills/be-ambitious" --skill be-ambitious --agent codex --project --copy
npx skills@1.11.0 list --agent codex
```

Look for `.agents/skills/be-ambitious/SKILL.md`. Open the project in Codex and use `$be-ambitious`. If you prefer to skip npm, create that directory and copy only the reviewed `SKILL.md` into it.

### Pi

```sh
pi install "$source_dir"
pi list
```

Keep the checkout in place. Start Pi and look for `/skill:be-ambitious` in command completion. For a single session instead, use `pi --skill "$source_dir/skills/be-ambitious"`.

### Hermes

For a manual install in the active Hermes home, run the following. If you use a named profile, set `HERMES_HOME` to its directory first.

```sh
skills_dir="${HERMES_HOME:-$HOME/.hermes}/skills"
mkdir -p "$skills_dir" &&
  mkdir "$skills_dir/be-ambitious" &&
  cp "$source_dir/skills/be-ambitious/SKILL.md" "$skills_dir/be-ambitious/"
hermes skills list --source local
```

Use `/be-ambitious` in a fresh chat. For an install through the Hub, use `hermes skills list --source hub` instead.

## Standalone Claude installs

For the shorter `/be-ambitious` invocation in Claude Code, choose a standalone copy instead of the plugin. From the checkout, install for your user with these commands. For a project copy, set `skills_dir` to the target project’s `.claude/skills` directory.

```sh
skills_dir="$HOME/.claude/skills"
mkdir -p "$skills_dir" &&
  mkdir "$skills_dir/be-ambitious" &&
  cp "$source_dir/skills/be-ambitious/SKILL.md" "$skills_dir/be-ambitious/"
```

For Claude.ai, put the [skill file](../skills/be-ambitious/SKILL.md) and [license](../LICENSE) inside a folder named `be-ambitious`. Zip that folder and upload it under Skills. On Windows you can create the same folder and zip in File Explorer.

## Updates and removal

Save local edits before updating or removing an installation. GitHub routes follow the repository’s default branch. Pinning the installer version leaves the skill revision free to change.

| Installation | Update | Remove |
| --- | --- | --- |
| Claude Code plugin | `claude plugin marketplace update be-ambitious` then `claude plugin update be-ambitious@be-ambitious` | `claude plugin uninstall be-ambitious@be-ambitious` then `claude plugin marketplace remove be-ambitious` if you no longer need the catalog |
| Codex via GitHub | `npx skills@1.11.0 update be-ambitious --project` in the target project | `npx skills@1.11.0 remove be-ambitious --agent codex` in that project |
| Pi via GitHub | `pi update git:github.com/tomkabel/be-ambitious` | `pi remove git:github.com/tomkabel/be-ambitious` |
| Hermes Hub | `hermes skills update be-ambitious` | `hermes skills uninstall be-ambitious` |

For local sources, update the checkout first. Reinstall copied skills from the same directory. Pi reads its local package directly, and `pi remove "$source_dir"` unregisters it. For manual copies, replace the reviewed file or remove only the directory you created. Check for other agents using a shared copy first. Restart the agent and repeat its list check.

## Migration and troubleshooting

- **Old clone at the skill path.** The former layout kept `SKILL.md` at the repository root. Save edits and move that clone outside the agent’s skills directory before updating it. Install from `skills/be-ambitious/` or use one of the routes above.
- **Wrong version or duplicate command.** Check user and project skills, plugin installs and shared `.agents/skills` directories. Compare the loaded file with the [source](../skills/be-ambitious/SKILL.md). Keep one route per agent.
- **Repository or skill missing.** Confirm that Git can read the repository and the selected revision contains the package. A private repository may require authentication. Use a checkout if the default branch still has the old layout.
- **Listed but inactive.** Start a fresh session in the target project or profile and use the exact invocation for that route. Try the [museum example](../README.md#try-it). Registration alone cannot establish that a model follows the instructions.
