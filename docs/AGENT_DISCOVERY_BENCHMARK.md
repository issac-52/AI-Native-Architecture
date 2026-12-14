# Real AI Agent source discovery experiment — Codex CLI and Claude Code

> **Status: runner implemented for Codex and Claude Code; real trials NOT YET EXECUTED for either agent.** No artificial/fabricated AI metrics are committed.

This is the missing bridge between deterministic Python grep timing and actual AI search/navigation performance.

The runner creates a **fresh isolated Git repository** containing only one profile's Java+React source code, randomizes trial order, and asks a pinned Codex model, in a **read-only sandbox**, to identify minimum code files for a quantity validation + UI error change. It does NOT ask the agent to implement the change.

Official non-interactive CLI reference: https://learn.chatgpt.com/docs/non-interactive-mode

## Cost-free preparation

From the repository root:

```bash
python3 -m unittest discover -s benchmarks/tests -v
python3 scripts/agent_discovery_trial.py --profiles layered ai_native --runs 3
```

The second command is a **dry run**: it only builds isolated fixtures and validates gold paths. It does not run AI or create benchmark results.

## Real trials (requires locally installed and authenticated Codex)

Choose a model actually available in your Codex account; pin its **exact identifier**:

```bash
python3 scripts/agent_discovery_trial.py --execute --model YOUR_CODEX_MODEL --profiles layered ai_native ddd hexagonal vertical_slice modular_monolith fsd_frontend --runs 3 --output results/agent-local
```

Each run can consume model usage. The script does not accept or write API keys, does not print credentials, does not call the CLI in GitHub Actions, and uses `--sandbox read-only --ephemeral`. It copies **only public study source files** to temporary isolated Git fixtures. Inspect logs before sharing; do not commit local traces blindly.

## Claude Code trials (added 2026-12-14)

The same prompt, JSON schema, fixtures, gold loci and scoring run against Claude Code with `--agent claude`:

```bash
python3 scripts/agent_discovery_trial.py --agent claude --profiles layered ai_native --runs 3   # dry run, free
python3 scripts/agent_discovery_trial.py --agent claude --execute --model YOUR_CLAUDE_MODEL --profiles layered ai_native ddd hexagonal vertical_slice modular_monolith fsd_frontend --runs 3
```

Results go to `results/agent-local/claude/` (gitignored). Differences from the Codex run, all of which must be reported with any comparison:

| Aspect | Codex | Claude Code |
|---|---|---|
| Invocation | `codex exec --json` | `claude -p --output-format stream-json --verbose` |
| Read-only guarantee | `--sandbox read-only` (OS sandbox) | only `Read,Glob,Grep` tools exposed (`--tools`); no shell, no write tools |
| Session isolation | `--ephemeral` | `--no-session-persistence --strict-mcp-config --setting-sources project --disable-slash-commands` |
| Generic rules file in fixture | `AGENTS.md` | `CLAUDE.md` (identical text) |
| Structured answer | `--output-schema` + last message | `--json-schema`; read from the result event, else the `StructuredOutput` tool call, else JSON result text |
| Token fields | `input_tokens` includes cached | uncached + cache-write + cache-read are summed into `input_tokens`; components kept in `cached_input_tokens` / `cache_creation_input_tokens` |
| Extra columns | — | `resolved_model` (alias → exact id), `cost_usd`, `num_turns` |

- **Do not rank agents by tokens.** System prompts, tool sets and tokenizers differ. Compare layouts *within* one agent+model; across agents compare only recall/precision and the *ordering* of layouts.
- Codex can run shell commands inside its sandbox while Claude Code is limited to three file tools here, so tool-call counts are not equivalent either.
- Pin an exact model id rather than an alias; `resolved_model` in `trials.csv` records what actually ran.
- The Claude parser was written against the event shapes emitted by Claude Code 2.1.346 (`system/init`, `assistant` content blocks, `result.usage`). The structured-answer path could only be unit-tested with synthetic events; **inspect the first real run's JSONL** before trusting a batch.
- An unauthenticated CLI returns `is_error: true`; such runs are recorded as invalid, never scored.

## What gets measured

- **Recall and precision** of two pre-registered, minimum relevant file loci for T01 (upper-bound validation + UI error message).
- **Wall-clock seconds** from CLI invocation through completion.
- **Input, cached-input and output tokens** from `turn.completed.usage` JSONL events.
- **Unique CLI tool calls** counted by `item.id`.
- Failure, timeout, unexpected writes, invalid output; failed parsing is **not silently counted as a success**.
- Model version, Codex CLI version, source fingerprint, base Git commit, prompt hash, UTC timestamp.

Files under `results/agent-local/`:
- `trials.csv`: one row per actual execution
- `summary.json`: aggregated empirical results
- `agent_recall.svg`, `agent_time.svg`: only when valid trials exist
- `RESULTS.md`: generated publishable report
- JSONL raw events and CLI stderr for independent review

## Caveats

1. **File selection is not code-change success.** Gold paths are proposed minimum loci, not the only correct implementation choices.
2. Token and time variation can reflect network latency, model updates, model reasoning effort, or nonuniform tool availability.
3. The default `--context code-only` excludes spec/AGENTS.md except a shared generic instruction to isolate structure effects. The optional `--context native-docs` adds AI-Native's domain docs, which intentionally changes the *context* variable and must be analyzed separately.
4. All runs use independent temporary Git repositories to prevent a model from seeing alternative architectures during one trial.
5. At least three trials per profile is a useful pilot, not enough to claim general superiority. Report error bars and replicate on different dates and tasks.
6. The runner does NOT include an automated coding-agent task benchmark with evaluator-controlled functional tests yet. That remains the next research stage.

## Privacy and publication

Codex authentication is local to your installed CLI; never commit `auth.json` or keys. Review raw agent logs and redact unexpected private content before manually publishing. The output directory is gitignored by default.
