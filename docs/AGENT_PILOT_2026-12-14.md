# Pilot: Claude Code read-only file discovery (2026-12-14)

First real agent measurements in this repository. Raw data: [`results/agent-claude/2026-12-14-sonnet-5-5/`](../results/agent-claude/2026-12-14-sonnet-5-5/RESULTS.md).

- Agent: Claude Code 2.1.241, model `claude-sonnet-5-5`, tools limited to Read/Glob/Grep
- Task: T01 discovery (name the minimum files to change; no edits), context `code-only`
- 7 layouts × 3 trials = 21 runs, randomized order, all valid; total reported cost ≈ US$1.13
- Run on Windows from commit `fa9b604`; per-run JSONL traces were kept local and are not published

| Layout | Recall (pre-registered) | Recall (adjudicated) | Tool calls (3 runs) | Median wall (s) | Mean cost (US$) |
|---|---:|---:|---|---:|---:|
| vertical_slice | 1.0 | 1.0 | 3, 4, 4 | 8.5 | 0.048 |
| ddd | 1.0 | 1.0 | 5, 5, 6 | 10.6 | 0.054 |
| modular_monolith | 1.0 | 1.0 | 5, 6, 6 | 10.7 | 0.054 |
| layered | 1.0 | 1.0 | 5, 6, 6 | 11.8 | 0.054 |
| hexagonal | 1.0 | 1.0 | 5, 5, 6 | 11.6 | 0.055 |
| ai_native | 1.0 | 1.0 | 6, 6, 6 | 11.8 | 0.056 |
| fsd_frontend | 0.5 | 1.0 | 6, 6, 6 | 12.6 | 0.056 |

## What the data supports

1. **The original hypothesis is not supported at this scale.** The domain-colocated `ai_native` layout was indistinguishable from `layered` in recall, tool calls, time and cost. The earlier sub-millisecond lexical-scan gaps (6.4% / 37.4%) did not carry over to a real agent.
2. **Discovery accuracy saturates.** With 6–15 source files per layout the agent found the pre-registered files in every non-FSD run. This fixture is too small to separate layouts by accuracy.
3. **One signal worth replicating: vertical slice.** All three vertical-slice runs used fewer tool calls (3–4) than every one of the other 18 runs (5–6), with correspondingly lower time and cost. A plausible reason is that use-case-named files (`create/CreateOrder.java`) let the agent stop reading earlier. n=3, one task, one model: a lead, not a finding.

## Scoring amendment (post hoc)

All three FSD runs returned `shared/api/orders.js` instead of the pre-registered `CreateOrderForm.jsx`, scoring 0.5. This reflects the gold definition, not an agent error: in the baseline frontend the HTTP error message is built inside `OrderApp.jsx`, so one file covers the UI half of T01; FSD moves that code to `shared/api/orders.js`. Either file is a defensible minimum locus.

`GOLD_ALTERNATIVES` now records this and `recall_adjudicated` is reported **next to**, never instead of, the pre-registered recall. Because the amendment was made after seeing results, future tasks should define accepted alternatives before any run.

## Limitations

- One task, one model, three trials per layout; no confidence intervals are meaningful.
- Four backend variants share the single-file baseline frontend, so the frontend half of the task is identical and trivially easy for them.
- ~32k of ~41k input tokens per run are the agent's cached fixed prompt; layout-dependent tokens are a small remainder. Compare tool calls, output tokens and cost rather than raw input tokens.
- Wall time includes network and model latency (layered ranged 9.0–15.5 s).
- Read-only file naming is not implementation success (Stage 2b).

## Reproduce / rescore

```bash
python3 scripts/agent_discovery_trial.py --rescore results/agent-claude/2026-12-14-sonnet-5-5   # no model call
python3 scripts/agent_discovery_trial.py --agent claude --execute --model claude-sonnet-5-5 --profiles layered ai_native ddd hexagonal vertical_slice modular_monolith fsd_frontend --runs 3
```
