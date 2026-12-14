# Actual Claude Code read-only discovery trials

This file is generated ONLY after an authenticated local Claude Code run.
The task is file selection, NOT autonomous implementation.

| Profile | Valid / Runs | Median recall (pre-registered) | Median recall (adjudicated) | Median tool calls | Median wall time (s) | Median input tokens |
|---|---:|---:|---:|---:|---:|---:|
| ai_native | 3/3 | 1.0 | 1.0 | 6 | 11.786 | 41647 |
| ddd | 3/3 | 1.0 | 1.0 | 5 | 10.645 | 41263 |
| fsd_frontend | 3/3 | 0.5 | 1.0 | 6 | 12.605 | 41507 |
| hexagonal | 3/3 | 1.0 | 1.0 | 5 | 11.626 | 41566 |
| layered | 3/3 | 1.0 | 1.0 | 6 | 11.788 | 41663 |
| modular_monolith | 3/3 | 1.0 | 1.0 | 6 | 10.681 | 41752 |
| vertical_slice | 3/3 | 1.0 | 1.0 | 4 | 8.499 | 40654 |

Invalid or unparsed runs are counted but **not scored as passing**.
Adjudicated recall accepts documented alternative loci added post hoc
(see GOLD_ALTERNATIVES); always report it next to the pre-registered recall.
Gold paths are expert-selected *minimum loci*, not a complete set of all viable changes.
Token counts are comparable across layouts for the same agent and model,
NOT across agents (different system prompts, tools and tokenizers).
See trials.csv, per-run JSONL and stderr for auditability.
