# Run recheck-1

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

| Model | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost |
|---|---|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | norules | 2 | 33% (0% to 100%) | 33% | 33% | 2 | 89% | 0 | $0.03 |
| claude-haiku-5-5 | rules | 2 | 100% (100% to 100%) | 100% | 100% | 2 | 100% | 0 | $0.02 |
| claude-opus-5-5 | norules | 2 | 100% (100% to 100%) | 100% | 100% | 2 | 100% | 0 | $0.50 |
| claude-opus-5-5 | rules | 2 | 100% (100% to 100%) | 100% | 100% | 2 | 100% | 0 | $0.47 |
| claude-sonnet-5-5 | norules | 2 | 67% (0% to 100%) | 67% | 67% | 2 | 100% | 0 | $0.22 |
| claude-sonnet-5-5 | rules | 2 | 100% (100% to 100%) | 100% | 100% | 2 | 100% | 0 | $0.20 |

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 | norules | T2 | 0 / 2 | 0% (0% to 66%) | 0% | 78% | 0 | 0 |
| claude-haiku-5-5 | norules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | norules | T6 | 0 / 2 | 0% (0% to 66%) | 0% | 88% | 0 | 0 |
| claude-haiku-5-5 | rules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-haiku-5-5 | rules | T6 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T6 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T6 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T6 | 0 / 2 | 0% (0% to 66%) | 0% | 99% | 0 | 0 |
| claude-sonnet-5-5 | rules | T2 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T4 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T6 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| claude-haiku-5-5 | norules | T2 | D6.MetodoPago | 2 |
| claude-haiku-5-5 | norules | T2 | D6.FormaPago | 2 |
| claude-haiku-5-5 | norules | T2 | D8.MetodoPago | 2 |
| claude-haiku-5-5 | norules | T2 | D8.FormaPago | 2 |
| claude-sonnet-5-5 | norules | T6 | S4.step3.Relacionados | 2 |
| claude-haiku-5-5 | norules | T6 | S4.step2.TipoDeComprobante | 2 |
| claude-haiku-5-5 | norules | T6 | S4.step3.TipoDeComprobante | 2 |
| claude-haiku-5-5 | norules | T6 | S4.step3.TipoRelacion | 2 |
| claude-haiku-5-5 | norules | T6 | S4.step3.Relacionados | 2 |
| claude-haiku-5-5 | norules | T6 | S4.step3.FormaPago | 2 |
| claude-haiku-5-5 | norules | T6 | S4.step3.Concepto.ClaveProdServ | 2 |
| claude-haiku-5-5 | norules | T6 | S4.step3.Concepto.ClaveUnidad | 2 |
| claude-haiku-5-5 | norules | T6 | S4.step3.Concepto.Descripcion | 2 |
| claude-haiku-5-5 | norules | T6 | S5.step1.Motivo | 1 |
