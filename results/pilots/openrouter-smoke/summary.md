# Run openrouter-smoke

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

| Model | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost |
|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | norules | 1 | 0% (0% to 0%) | 0% | 0% | 1 | 93% | 0 | $0.07 |
| google/gemini-4-argon | norules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $0.03 |
| openai/gpt-6.1-sol | norules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $0.00 |
| x-ai/grok-4.7 | norules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $0.02 |

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | norules | T1 | 0 / 1 | 0% (0% to 79%) | 0% | 93% | 0 | 0 |
| google/gemini-4-argon | norules | T1 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T1 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T1 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | norules | T1 | R3.DomicilioFiscalReceptor | 1 |
