# Run pilot-1

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

| Model | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost |
|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | rules | 2 | 100% (100% to 100%) | 100% | 100% | 2 | 100% | 0 | $0.90 |

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | rules | T1 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T3 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T5 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T6 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T7 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
