# Run probe-T9

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

| Model | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost |
|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | norules | 2 | 50% (50% to 50%) | 100% | 0% | 2 | 99% | 0 | $0.34 |
| openai/gpt-6.1-sol | norules | 2 | 50% (50% to 50%) | 100% | 0% | 2 | 99% | 0 | $0.12 |
| x-ai/grok-4.7 | norules | 2 | 100% (100% to 100%) | 100% | 100% | 2 | 100% | 0 | $0.65 |

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | norules | T9 | 1 / 2 | 50% (9% to 91%) | 0% | 99% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T9 | 1 / 2 | 50% (9% to 91%) | 0% | 99% | 0 | 0 |
| x-ai/grok-4.7 | norules | T9 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| claude-opus-5-5 | norules | T9 | TrasladosP[002 Tasa 0.000000].BaseP | 1 |
| claude-opus-5-5 | norules | T9 | Totales.TotalTrasladosBaseIVA0 | 1 |
| openai/gpt-6.1-sol | norules | T9 | Totales.TotalRetencionesISR | 1 |
| openai/gpt-6.1-sol | norules | T9 | Totales.TotalTrasladosBaseIVA0 | 1 |
