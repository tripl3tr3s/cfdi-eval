# Pilot runs (earlier task version)

These two runs used the task version at commit `0691e94`, before T2, T4 and T6 were hardened. They are kept as the evidence for that change. They are not results for the current tasks: do not regrade them with the current graders. T4's answer shape changed, so every T4 sample would fail.

Each run folder keeps the exact prompts that were sent (`prompts/`) and the run settings (`run_config.jsonl`).

| Run | Models | Conditions | Trials | Pass rate with the rulebook | Pass rate without | Cost |
|---|---|---|---|---|---|---|
| `pilot-1` | Opus 5.5, effort high | rules | 2 | 100% | not run | $0.90 |
| `pilot-2` | Sonnet 5.5 and Haiku 5.5, effort high | rules, norules | 2 | 100% and 100% | 86% and 64% | $0.91 |

What they showed:

- Prompt caching works: every second trial read its whole prompt from cache.
- No API errors, and one truncated answer (Haiku, T6 without the rulebook, at the 16,000-token output limit).
- With the rulebook every model passed every task, so the tasks could not rank models. T2, T4 and T6 were made harder in response (see each task's README).
- Every failure without the rulebook was a model error, checked against the task specs. No grader false fails were found.
