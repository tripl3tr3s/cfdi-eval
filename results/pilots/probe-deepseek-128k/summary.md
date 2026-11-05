# Run probe-deepseek-128k

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

Cost per full run is the cost of one trial of every task in the run; Total is every trial.

| Model (version served, settings) | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost per full run | Total cost |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 (max_tokens 128000, reasoning_effort high) | norules | 1 | 0% (0% to 0%) | 0% | 0% | 1 | 92% | 0 | $0.07 | $0.07 |

![Pass rate per model with 95% interval](pass_rate.svg)

![Trials passed per model and task](per_task.svg)

Transcripts of every trial: [transcripts/index.md](transcripts/index.md).

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | norules | T10 | 0 / 1 | 0% (0% to 79%) | 0% | 92% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R2.acceptance | 1 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R3.acceptance | 1 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R6.acceptance | 1 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R7.acceptance | 1 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R9.acceptance | 1 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R12.acceptance | 1 |
