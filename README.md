# be-ambitious

**Give your agent a task, and it looks for the decision behind it, tests the assumptions that matter and shows how to check the result.**

Works as a skill in **Claude Code**, **Codex**, **Pi** and **Hermes Agent**. The [skill](skills/be-ambitious/SKILL.md) is a single Markdown file. It has no runtime dependencies.

<p align="center">
  <img src="assets/banner.jpg" alt="/be-ambitious by Tom Kristian Abel | kräkker, surrounded by graffiti of coding prompts" width="900">
</p>

<div align="center">

[![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757?style=for-the-badge)](#claude-code)
[![Codex](https://img.shields.io/badge/Codex-skill-202123?style=for-the-badge)](#codex)
[![Pi](https://img.shields.io/badge/Pi-skill-2D7D6E?style=for-the-badge)](#pi)
[![Hermes Agent](https://img.shields.io/badge/Hermes%20Agent-skill-4B3B8F?style=for-the-badge)](#hermes-agent)
[![License](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)](LICENSE)

</div>

## The problem

A museum gets 120 visitors on Wednesday and 107 on Thursday. The board wants to cut Thursday hours. If your agent only compares daily totals, it can write a persuasive case for a cut while missing the most important fact. The museum was open an hour less on Thursday.

## What be-ambitious does

| Approach | What the agent asks | In the museum example |
| --- | --- | --- |
| **Altitude** | What decision does this work support? | Decide whether the evidence justifies cutting hours. |
| **Depth** | Which records or measurements could change the answer? | Check the opening hours and compare visitors per hour. |
| **Range** | Does another field have a useful method? | Skip it here. The attendance records already answer the immediate question. |

The agent chooses the approaches that help and delivers what you asked for. A rewritten prompt can propose a different format or workflow and explain why. If the agent pursues a stretch goal, it reports that separately from your requirements.

## Quick start

**Working from this checkout?** Use the [local setup](docs/install.md#from-a-checkout). The GitHub commands below require the packaged skill on the default branch.

Choose one agent, run its commands in a terminal with Git installed, then start a fresh chat.

### Claude Code

```sh
claude plugin marketplace add tomkabel/be-ambitious
claude plugin install be-ambitious@be-ambitious
claude plugin list
```

Look for an enabled plugin. In chat, use `/be-ambitious:be-ambitious`.

### Codex

Run from your target project with Node.js 22.20.0 or later and npm.

```sh
npx skills@1.11.0 add tomkabel/be-ambitious --skill be-ambitious --agent codex --project --copy
npx skills@1.11.0 list --agent codex
```

Look for `.agents/skills/be-ambitious`. In chat, use `$be-ambitious`.

### Pi

```sh
pi install git:github.com/tomkabel/be-ambitious
pi list
```

Look for the repository in the package list. In chat, use `/skill:be-ambitious`.

### Hermes Agent

```sh
hermes skills inspect tomkabel/be-ambitious/skills/be-ambitious
hermes skills install tomkabel/be-ambitious/skills/be-ambitious
hermes skills list --source hub
```

Review the scan before accepting. In chat, use `/be-ambitious`.

### Try it

Paste your agent’s invocation followed by this example. The example includes all the data you need.

> Our museum had 120 visitors in six open hours on Wednesday and 107 in five hours on Thursday. Should we cut Thursday hours because visits fell? Advise the board in at most 80 words.

Check the answer yourself. Visits per open hour **rose from 20 to 21.4**, a 7% increase. These two days alone cannot establish a trend or tell you which hour to cut. The recommendation should fit within 80 words.

See the [installation guide](docs/install.md) for local installs, standalone Claude skills, updates, removal and troubleshooting.

## How to use it

| Request after the invocation | What you get |
| --- | --- |
| “Advise the board in at most 80 words.” | The recommendation first, with a brief explanation and evidence within the word limit. |
| “Rewrite this prompt for a museum analyst…” | A brief and one copyable prompt. The agent stops there. |
| “Rewrite this prompt and run it…” | The agent inspects the inputs and uses the rewritten prompt as the plan, then reports results, evidence and any deviations. |

An invocation on its own uses your latest substantive request. If there is none, the agent asks for one. You can also ask in plain language, such as “What would a top expert do here?”

The skill grants no additional permissions. Access to records, software and services depends on your agent and the task. If a check requires missing data or real participants, the agent should tell you what remains unverified.

## Testing and contributing

Edit [the skill](skills/be-ambitious/SKILL.md) in one place. Run these checks from the repository root with Node.js and Claude Code installed.

```sh
node --test tests/install.test.mjs
claude plugin validate . --strict
claude plugin validate skills --strict
```

When changing installation instructions, try the [checkout steps](docs/install.md#from-a-checkout) in a clean profile. Check that the agent finds one copy and try the museum example.

## Project layout

| Path | Purpose |
| --- | --- |
| [skills/be-ambitious/SKILL.md](skills/be-ambitious/SKILL.md) | Instructions shared by all four agents |
| [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json) | Claude Code marketplace |
| [skills/.claude-plugin/plugin.json](skills/.claude-plugin/plugin.json) | Claude Code plugin |
| [package.json](package.json) | Pi skill discovery |
| [docs/install.md](docs/install.md) | Setup and maintenance |

## Credits and license

[RoboNuggets](https://www.skool.com/robonuggets) created the original skill based on Felix Rieseberg’s [How to be more ambitious](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/). [DannyMac180](https://github.com/DannyMac180/skills/tree/main/be-ambitious) made an earlier prompt-only version. The nouns-to-verbs technique comes from Tom Kelley and Jonathan Littman’s *The Art of Innovation*.

[MIT License](LICENSE) · Copyright © 2026 RoboNuggets
