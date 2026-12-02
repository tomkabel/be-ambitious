# Provider / model insertion-point audit ("can model X be plugged into tool Y?")

For a request that names N hosted models (an aggregator catalog, a gateway key)
and M installed tools, and asks whether any of them "could be leveraged ... and
provide an improvement". The answer is a per-model verdict backed by source and
live probes — never a documentation reading, because vendor docs describe intent
and the installed package describes what runs.

## The three-question ladder

Answer in this order, per model. Stop at the first NO; that row is finished.

1. **Does the capability exist in the tool's own code?** Grep the tool's own
   package directory for the capability noun (embedding, rerank, vector, sparse).
   Report `file:line` and the count of matching files. A zero here is the finding.
2. **Does it read a config surface?** Find the env-var or config-key names that
   select the provider, base URL, model id and key. Those names are the whole
   wiring cost — quote them verbatim.
3. **What does wiring cost?** Config-only (env vars), or code (a hook that does
   not exist yet, e.g. a rerank step in a fusion function)? Say which, and name
   the file that would change.

## Step 0 — locate the package dir before grepping

Grepping the whole `site-packages` tree returns third-party noise that shares the
vocabulary (a tokenizer's embedding-model table, a web framework's `base_url`,
a font library's "no embedding permitted") and reads as a false negative.

```sh
SP=/path/to/uv/tools/<tool>/lib/python3.*/site-packages
ls -d $SP/<pkg>*          # find the tool's OWN package dir
find $SP/<pkg> -name '*.py' | wc -l
grep -rniE 'embedding|rerank|base_url|api_key' --include=*.py $SP/<pkg> | head -40
```

Also read the CLI's own help for the capability: a subcommand list (`embed`,
`eval`, `enrich`) is independent evidence that the hook exists, and `eval`
subcommands often name the benchmark that becomes the verifier.

## Catalog probe — existence AND capability in one call

Fetch the aggregator's model listing with the key already in the environment
(the provider's own auth header; never paste a key into a command line), save it
to a file, then parse for the endpoint-type field. **Read the field the provider
actually ships — there is no single shape, and reading the wrong one produces a
false "this aggregator has no embedding models".**

new-api / one-api style gateways (`supported_endpoint_types`):

```python
import json
d = json.load(open('/tmp/models.json')); ms = d.get('data', [])
print("total names:", len(ms))
for m in ms:
    if any(w in m['id'].lower() for w in ('embedding', 'rerank')):
        print(f"  {m['id']} | type={m.get('model_type')} | eps={m.get('supported_endpoint_types')}")
```

`supported_endpoint_types` is load-bearing: `['Embedding']`, `['rerank']`,
`['openai']`, `['openai-response']`. A model id containing "embedding" is not
proof; a model id containing neither word can still be a chat model in the right
slot.

OpenRouter style (`architecture.output_modalities`, **and the listing is
modality-filtered by QUERY PARAM, not by a field on a global list**):

```sh
curl -s "$BASE/models"                              # chat-only: 0 embed/rerank ids
curl -s "$BASE/models?output_modalities=embeddings"  # the embedding catalog
curl -s "$BASE/models?output_modalities=rerank"      # the rerank catalog
```

The default `GET /v1/models` on such a router returns only chat models — zero
ids contain `embed` even though `POST /v1/embeddings` and `POST /v1/rerank`
answer HTTP 200 for ids in the filtered slices. A resolver or "not in catalog"
gate built on the default listing therefore returns `missing` for every
embedding/rerank id and silently skips the whole arm: the three-question ladder's
false negative, one layer up. Fetch every modality slice you need, publish each
slice's name count beside the default listing's count, and stamp the count with
its fetch time — these slices drift between fetches minutes apart (observed
42 → 45), so the count is a name count, never a capacity claim. Keep the
unfiltered resolution as its own artifact and report it as CONTEXT rather than as
a gate: it is a property of the provider's listing, not of your harness, and a
gate that can never go green stops carrying information.

On such a router `GET /v1/models` is also public: it answers 200 with no auth
header, so "the catalog loaded" proves nothing about the key.

Publish the advertised name count beside the usable subset count.

## Live probe per endpoint type

- Embedding: POST `/v1/embeddings` with the model id and a one-element input;
  assert HTTP 200 and print `len(embedding)` — the dimension is what the tool's
  provider layer must match, and a mismatched dim is a silent-corruption defect.
- Rerank: POST `/v1/rerank` with a query and a document list; assert 200 and print
  the response shape (`results[].relevance_score`). The shape matters: a fusion
  hook consumes scores, not text.
- Chat: POST `/v1/chat/completions`; assert 200 and a non-empty `choices[0]`.

## Verdict table (the deliverable)

One row per model, three columns, no prose padding:

| Model | Hook location | Wiring cost | Measured benefit |
|---|---|---|---|
| `<id>` | `pkg/module.py:NNN` or `none (grep 0 hits)` | config-only: `VAR_A`, `VAR_B` / code: `file.py` | number, or `not measured — see gate` |

Then the sentence the requester actually needs: which of the N models is
plug-and-play, which needs code, which has no hook at all. Two of three models
having no insertion point is a normal, publishable outcome — write it plainly
instead of finding a use for every model.

## Wiring cost example (OpenAI-compatible embedding provider)

A well-built local tool that speaks OpenAI `/v1/embeddings` exposes the provider
selection as env vars; the exact names drift per version, so re-grep them:

```sh
export CRG_ACCEPT_CLOUD_EMBEDDINGS=1     # opt-in gate for cloud providers
export CRG_OPENAI_API_KEY="$AGG_KEY"
export CRG_OPENAI_BASE_URL="https://<aggregator>/v1"
export CRG_OPENAI_MODEL="text-embedding-3-large"
```

Then prove the route from the persisted row, not the exit code:

```sh
sqlite3 .<tool>/graph.db "select provider, count(*) from embeddings group by provider"
# expect: openai:<model>@<base_url>|<n>
```

A provider string naming the aggregator base URL is the anti-fallback proof. The
CLI printing "Embedded N nodes" is not.

## Pitfalls

- **A `.py` module named for the capability can be a dead end if the CLI has no
  subcommand reaching it.** Confirm both: the module AND an argv path into it.
- **The base URL is part of the provider identity.** Tools that key cached vectors
  on the provider string will re-embed when you change the base URL — that is
  correct behaviour, not a bug, and it means a base-URL edit invalidates the
  index.
- **Cloud embeddings behind an opt-in env var stay silent when the var is unset.**
  The run falls back to the local provider and still reports success. Assert the
  persisted provider string, or the fallback is invisible.
- **Dimension mismatch is a silent-corruption class.** 3072-dim vectors against a
  schema expecting 1536 either error late or compare wrong. Print the dimension
  from the live probe and compare against the tool's default before wiring.
- **An embedding provider with no rerank hook does not accept a rerank model.**
  Both are "retrieval" in the catalog and neither is a substitute for the other;
  check the endpoint type, not the model_type label.
- **The SERVED model string is not the requested id, and it may appear in no
  listing at all.** Cohere serves `embed-v5.0-fast` / `rerank-v5.0-fast` for
  `cohere/embed-5-fast` / `cohere/rerank-5-fast`; a verifier that re-resolves the
  served string against the catalog then flags a perfectly correct request as a
  defect and fails the good arm. Reconcile by vendor and record `requested_id`
  beside `served_id`; treat a vendor-consistent alias as success.
- **A rerank catalog entry can price at `prompt: 0, completion: 0` while the
  response carries real cost.** Price rerank from the response usage
  (`usage.total_tokens` / `usage.cost`), never from the zeroed catalog entry, and
  print the measured cost rather than estimating it from a table.
- **Provider determinism is a measurement at the SCALE THE BENCH RUNS AT — not a
  doc claim, and not a one-element probe.** "Identical input returns identical
  vectors" is often false in practice, and which model varies is not predictable
  from a small probe: at batch size 64 over 5 repeats of a 121-query set, two of
  three models returned 5/5 distinct vector sets (max |Δ| 1.3e-3 and 6.3e-3) while
  the third was byte-identical — and the same three models had ranked the other way
  round under a one-element probe. Batch composition perturbs vectors too (the same
  text alone vs inside a batch of 3 differed by 1.2e-4). So cache the query vectors,
  freeze the batch boundaries, re-run the FULL query set R≥5 times, and publish the
  distinct-vector-set counts, max |Δ| and the per-query rank changes; declaring
  "deterministic" from the docs, from one green run, or from a single-input probe is
  the vacuous-judge error.
- **A harness that advertises stages in its docstring can have no entry point.**
  A Python module with no `if __name__ == "__main__"` block exits 0 with empty
  stdout when invoked — a silent no-op that reads as success. Run `--help` or
  `--dry-run` and REQUIRE non-empty output before trusting the invocation; exit 0
  plus empty output means the subcommand does not exist, so name the sibling file
  that does have the CLI before writing the procedure.
