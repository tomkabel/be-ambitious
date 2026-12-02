---
author: Hermes Agent
metadata:
  hermes:
    tags: [firecrawl, depth-axis, web-audit, instrumentation]
    related_skills: [be-ambitious, audit-evidence]
---

# Firecrawl instrumentation for Depth-axis web audits

Firecrawl MCP (firecrawl-agent, firecrawl-scrape, firecrawl-crawl, firecrawl-search)
replaces web_search/web_extract as the primary instrument when the task is a
Depth-axis audit of a live site. It delivers raw structured dumps — no LLM
summarization — suitable for evidence-grounded analysis.

## When to use

Depth-axis web audit: the task is "audit this site", "full analysis of X",
"harsh critique" of a web property. Firecrawl gives you the crawl topology, all
page content, and off-site mentions in structured form. web_search/web_extract
supplement for targeted queries (funding, competitors, press).

## Firecrawl MCP routing

Firecrawl runs at a local gateway address (e.g. `http://localhost:3002`).
Route through the standard MCP tool call path:

1. `tool_search` with queries like `firecrawl firecrawl_scrape`, `firecrawl
   firecrawl_crawl` to confirm the tool names
2. `tool_describe` with the exact tool names returned
3. `tool_call` with the described schema

Do NOT attempt to call firecrawl REST endpoints directly from terminal — route
through the MCP server's tool interface.

## Three-tool pattern for full-site audit

Dispatch two parallel subagents, each as a leaf node:

**Subagent 1 — Site content:**
- `firecrawl_scrape` on the main URL → full page markup + metadata
- `firecrawl_crawl` for full site crawl → crawl topology, per-page metadata
- `firecrawl_search` for off-site mentions → LinkedIn, GitHub, press
- Save outputs to scratch JSON files

**Subagent 2 — Competitive intelligence:**
- `web_search` for tech stack, funding, competitors, press
- `web_extract` on any funding/press/LinkedIn pages found
- Combine with Subagent 1's data

Both subagents write their outputs to `~/.hermes/cache/scratch/`.
The parent aggregates and compiles the final audit.

## Firecrawl parameter quirks (observed)

- `firecrawl_scrape`: use `formats=[...]` parameter, NOT `scrapeOptions=...`.
  The former works; the latter is silently ignored and defaults to markdown.
- `firecrawl_crawl`: returns a large JSON (926KB+ for a 43-page site). The
  result includes per-page objects with url, title, markdown, links, metadata.
  Save to scratch; do not try to hold the full content in context.
- `firecrawl_search`: returns off-site mentions only (LinkedIn, GitHub, press).
  Not a full crawl — supplement with `web_search` for Google-indexed results.
- All three tools save outputs to the workspace path printed in the result.
  Read the saved files, not the tool result content, for large crawls.

## Output shape for web audit

Write the audit to `~/.hermes/cache/scratch/<target>-audit-<date>.md`.

Structure:
1. What the product actually is (1–2 sentences, verified from source)
2. Product/concept critique
3. Technical critique (strongest section for a security/product audit)
4. Business/team critique
5. Marketing/positioning critique
6. Visual/UX critique (if applicable)
7. Strategic assessment — what they got right vs. wrong
8. The verdict — one-paragraph bottom line

For "harsh critique" audits: no softening language, no "interestingly", no
"it's worth noting", no praise wrapping a problem. Name the failure directly.
State what is true from the evidence; do not hedge observations that are clearly
supported by the data.
