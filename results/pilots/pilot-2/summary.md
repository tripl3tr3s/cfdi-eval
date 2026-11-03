# Run pilot-2

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

| Model | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost |
|---|---|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | norules | 2 | 64% (29% to 93%) | 71% | 57% | 2 | 89% | 0 | $0.05 |
| claude-haiku-5-5 | rules | 2 | 100% (100% to 100%) | 100% | 100% | 2 | 100% | 0 | $0.04 |
| claude-sonnet-5-5 | norules | 2 | 86% (57% to 100%) | 86% | 86% | 2 | 100% | 0 | $0.40 |
| claude-sonnet-5-5 | rules | 2 | 100% (100% to 100%) | 100% | 100% | 2 | 100% | 0 | $0.42 |

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | norules | T1 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | norules | T2 | 0 / 2 | 0% (0% to 66%) | 0% | 86% | 0 | 0 |
| claude-haiku-5-5 | norules | T3 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | norules | T4 | 1 / 2 | 50% (9% to 91%) | 0% | 93% | 0 | 0 |
| claude-haiku-5-5 | norules | T5 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | norules | T6 | 0 / 2 | 0% (0% to 66%) | 0% | 45% | 1 | 0 |
| claude-haiku-5-5 | norules | T7 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T1 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T3 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T5 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T6 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T7 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T1 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T3 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T5 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T6 | 0 / 2 | 0% (0% to 66%) | 0% | 98% | 0 | 0 |
| claude-sonnet-5-5 | norules | T7 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T1 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T3 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T5 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T6 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T7 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| claude-sonnet-5-5 | norules | T6 | S4.step3.Relacionados | 2 |
| claude-haiku-5-5 | norules | T2 | D6.MetodoPago | 2 |
| claude-haiku-5-5 | norules | T2 | D6.FormaPago | 2 |
| claude-haiku-5-5 | norules | T4 | TrasladosDR[0.160000].ImporteDR | 1 |
| claude-haiku-5-5 | norules | T4 | TrasladosP[0.160000].ImporteP | 1 |
| claude-haiku-5-5 | norules | T6 | S4.step2.TipoRelacion | 1 |
| claude-haiku-5-5 | norules | T6 | S4.step2.Relacionados | 1 |
| claude-haiku-5-5 | norules | T6 | S4.step3.Relacionados | 1 |
| claude-haiku-5-5 | norules | T6 | S4.step3.FormaPago | 1 |
| claude-haiku-5-5 | norules | T6 | S4.step3.Concepto.Descripcion | 1 |
