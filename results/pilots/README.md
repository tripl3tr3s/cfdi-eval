# Pilot runs (earlier task versions)

`pilot-1` and `pilot-2` used the task version at commit `0691e94`, before T2, T4 and T6 were hardened. `recheck-1` used the hardened tasks at commit `5fa5f84`, before the instructions stopped citing rule IDs and before the graders accepted every legally valid answer. They are kept as the evidence for those changes. They are not results for the current tasks: do not regrade them with the current graders. T4's answer shape changed, so every T4 sample would fail.

Each run folder keeps the exact prompts that were sent (`prompts/`) and the run settings (`run_config.jsonl`).

| Run | Models | Conditions | Trials | Pass rate with the rulebook | Pass rate without | Cost |
|---|---|---|---|---|---|---|
| `pilot-1` | Opus 5.5, effort high | rules | 2 | 100% | not run | $0.90 |
| `pilot-2` | Sonnet 5.5 and Haiku 5.5, effort high | rules, norules | 2 | 100% and 100% | 86% and 64% | $0.91 |
| `recheck-1` | Opus 5.5, Sonnet 5.5, Haiku 5.5 on T2, T4, T6 only, effort high, 32,000 max tokens | rules, norules | 2 | 100%, 100%, 100% | 100%, 67%, 33% | $1.44 |

What they showed:

- Prompt caching works: every second trial read its whole prompt from cache.
- No API errors, and one truncated answer (Haiku, T6 without the rulebook, at the 16,000-token output limit).
- With the rulebook every model passed every task, so the tasks could not rank models. T2, T4 and T6 were made harder in response (see each task's README).
- Failures without the rulebook were first all judged model errors against the task specs. One was not: Haiku's T2 answer of PPD / 99 for a cheque due in the month of issue (`pilot-2`, and again in `recheck-1`) declines the same-month option, which the law allows. It was a grader false fail, found once the no-rulebook condition became the main score.
- `recheck-1`: the hardened T2, T4 and T6 still gave 100% for every model with the rulebook. This led to making the no-rulebook condition the main score. Regraded with the current graders, Haiku's two T2 failures without the rulebook pass: both declined the same-month option, which is legal. That is why graders now accept every legally valid answer.
