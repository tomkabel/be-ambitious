<!-- agent-graph:routing -->
## Knowledge graph routing

Use the graph to narrow scope, then verify exact source before editing.
An empty or stale graph result is not proof that code does not exist.

- Definition/concept: `semantic_search_nodes_tool`; callers/imports: `query_graph_tool`.
- Refactor/review: `get_impact_radius_tool` and `get_review_context_tool` before reading broadly.
- Architecture: `list_communities_tool`, then `get_community_tool`; avoid unbounded graph dumps.
- Exact strings, regexes, logs, and config values: use grep directly.
- If the graph misses a result, verify it with an exact text search.
<!-- /agent-graph:routing -->
