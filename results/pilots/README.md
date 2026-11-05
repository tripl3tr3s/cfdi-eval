# Pilot runs

Every exploratory run lives here: small runs used to check cost, caching, the harness, and whether the tasks
separate models. They are not the submission's results, which are in `results/raw/`. Several were made on earlier
task versions (see the Commit column); do not regrade those with the current graders, since T4's answer shape changed
and every T4 sample would fail. A resumed run refuses to mix prompt versions. Runs made after the commit that follows `139bde0`
record their commit in `run_config.jsonl` (`git_commit`, `git_dirty`); for the runs below the commit was read from
the git history at each run's timestamp.

Each run folder keeps the exact prompts that were sent (`prompts/`) and the run settings (`run_config.jsonl`).

| Run | Commit | Task version | Models | Conditions | Trials | Pass rate with the rulebook | Pass rate without | Cost |
|---|---|---|---|---|---|---|---|---|
| `pilot-1` | `0691e94` | original | Opus 5.5, effort high | rules | 2 | 100% | not run | $0.90 |
| `pilot-2` | `0691e94` | original | Sonnet 5.5 and Haiku 5.5, effort high | rules, norules | 2 | 100% and 100% | 86% and 64% | $0.91 |
| `recheck-1` | `5fa5f84` | hardened T2, T4, T6; old instructions and graders | Opus 5.5, Sonnet 5.5, Haiku 5.5 on T2, T4, T6 only, effort high, 32,000 max tokens | rules, norules | 2 | 100%, 100%, 100% | 100%, 67%, 33% | $1.44 |
| `openrouter-smoke` | `139bde0` | current | GPT-6.1 Sol, Gemini 4 Argon, Grok 4.7, DeepSeek V4 Pro 0813 on T1 only, effort high | norules | 1 | not run | 100%, 100%, 100%, 0% | $0.12 |
| `frontier-pilot-1` | `139bde0` | current | Opus 5.5, GPT-6.1 Sol, Gemini 4 Argon, Grok 4.7, DeepSeek V4 Pro 0813, effort high, 32,000 max tokens | norules | 1 | not run | 100%, 100%, 86%, 100%, 57% | $2.93 |
| `probe-T9` | `ce81ad3` + uncommitted T9 build | T9 first version (answer template named the RetencionP attributes) | Opus 5.5, GPT-6.1 Sol, Grok 4.7, effort high, 32,000 max tokens | norules | 2 | not run | 50%, 50%, 100% | $1.11 |
| `frontier-1` | `6d5fac7` | current | Opus 5.5, GPT-6.1 Sol, Grok 4.7 on T8, T10, T11, T12, effort high, 32,000 max tokens | norules | 2 | not run | 38%, 75%, 0% | $5.69 |
| `probe-deepseek-128k` | `b47b28c` + uncommitted README | current | DeepSeek V4 Pro 0813 on T10 only, effort high, 128,000 max tokens | norules | 1 | not run | 0% (92% of fields) | $0.07 |

What they showed:

- Prompt caching works: every second trial read its whole prompt from cache.
- No API errors, and one truncated answer (Haiku, T6 without the rulebook, at the 16,000-token output limit).
- With the rulebook every model passed every task, so the tasks could not rank models. T2, T4 and T6 were made harder in response (see each task's README).
- Failures without the rulebook were first all judged model errors against the task specs. One was not: Haiku's T2 answer of PPD / 99 for a cheque due in the month of issue (`pilot-2`, and again in `recheck-1`) declines the same-month option, which the law allows. It was a grader false fail, found once the no-rulebook condition became the main score.
- `recheck-1`: the hardened T2, T4 and T6 still gave 100% for every model with the rulebook. This led to making the no-rulebook condition the main score. Regraded with the current graders, Haiku's two T2 failures without the rulebook pass: both declined the same-month option, which is legal. That is why graders now accept every legally valid answer.
- `openrouter-smoke`: one request per OpenRouter model to check the harness end to end before spending more. All four answered without API errors or cut-off answers; DeepSeek's one wrong field (postal code 00000 for the global invoice receiver) is a model error.
- `frontier-pilot-1`: one try per task, so a screen, not a ranking. Opus, GPT-6.1 Sol and Grok 4.7 passed all seven tasks without the rulebook. Two answers were cut off at the 32,000-token limit with no answer written (Gemini T2, DeepSeek T6: all tokens spent reasoning); they score as fails but are not wrong answers. DeepSeek's two wrong answers are model errors: the global invoice postal code (T1) and EquivalenciaDR inverted to 18 (T5), the trap the task was built for. GPT-6.1 Sol used about a tenth of the output tokens of the others (cost $0.13 for seven tasks against $0.59 to $0.83).
- `probe-T9`: the difficulty probe for the first frontier task. Two of six tries failed, both on arithmetic in the P-level conversion and Totales: Opus divided 261.715774 by 0.8666666667 as 301.987431 (correct 301.979739); Sol multiplied 394.120149 x 18.20 as 7,173.61 (correct 7,172.99) and wrote the 0% base total 1.00 short. Both are model errors; every knowledge trap (three-way EquivalenciaDR, parcialidad 3, exempt line, one RetencionP per impuesto, Totales in MXN) was handled in all six tries. After the probe the answer template was made neutral (it had named RetencionP's two attributes) and RetencionP's shape became graded; regrading the six samples with that grader gives the same results.
- `frontier-1`: the first run of the frontier tier (T9 was probed separately in `probe-T9`), used to check difficulty and cost before the final run. Every failure was checked against the primary sources and is a model error; the same traps (T8 F03, T10 R2, T11 FormaPago, T12 subsidy) came back in `final-1`. Grok 4.7 ignored the 32,000-token limit (up to 79,000 completion tokens) and took 8 to 18 minutes per answer. The selected transcripts are in `frontier-1/selected-transcripts/`.
- `probe-deepseek-128k`: in `final-1` every DeepSeek answer was cut off at the 32,000-token limit with no answer written. This one try checked whether a higher limit lets it finish before rerunning. It finished with 33,305 output tokens (DeepSeek's own host, 5 minutes) and missed R2 and R12 like the other models, so DeepSeek was rerun at 128,000 tokens as `final-1-deepseek-128k`.
