# Run final-1-deepseek-128k

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

Cost per full run is the cost of one trial of every task in the run; Total is every trial.

| Model (version served, settings) | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost per full run | Total cost |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 (max_tokens 128000, reasoning_effort high) | norules | 3 | 0% (0% to 0%) | 0% | 0% | 3 | 81% | 0 | $0.48 | $1.44 |
| deepseek/deepseek-v4-pro-0813 (max_tokens 128000, reasoning_effort high) | rules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $0.35 | $0.35 |

![Pass rate per model with 95% interval](pass_rate.svg)

![Trials passed per model and task](per_task.svg)

Transcripts of every trial: [transcripts/index.md](transcripts/index.md).

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | norules | T10 | 0 / 3 | 0% (0% to 56%) | 0% | 84% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | 0 / 3 | 0% (0% to 56%) | 0% | 71% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T12 | 0 / 3 | 0% (0% to 56%) | 0% | 85% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T8 | 0 / 3 | 0% (0% to 56%) | 0% | 78% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T9 | 0 / 3 | 0% (0% to 56%) | 0% | 85% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | rules | T10 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | rules | T11 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | rules | T12 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | rules | T8 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | rules | T9 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R3.acceptance | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R12.can_cancel | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R12.acceptance | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R12.Motivo | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | R12.replacement_first | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S1.DomicilioFiscalReceptor | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S1.FormaPago | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S1.concepto[A-1001].Descripcion | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S1.concepto[A-1002].Descripcion | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S1.concepto[A-1003].Descripcion | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S1.concepto[A-1004].Descripcion | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S2.DomicilioFiscalReceptor | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S2.send_by | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S2.concepto[1].Descripcion | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S3.Meses | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S3.DomicilioFiscalReceptor | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S3.send_by | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S3.concepto[1].Descripcion | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S4.DomicilioFiscalReceptor | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S4.send_by | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S5.step1.action | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S5.step1.UUID | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S5.step1.Motivo | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S5.step2.action | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S5.step2.TipoDeComprobante | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S5.step2.Rfc | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S6.step_count | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S6.step1.TipoDeComprobante | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S6.step1.Rfc | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S6.step1.TipoRelacion | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S6.step2.action | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S6.step2.TipoDeComprobante | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | S6.step2.Rfc | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T8 | F07.fields | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T8 | F13.fields | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T8 | F13.Comprobante/CfdiRelacionados/@TipoRelacion | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T8 | F19.fields | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T8 | F19.Comprobante/Complemento/Pagos/Pago/DoctoRelacionado/@EquivalenciaDR | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T12 | E1.subsidio_aplicado | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T12 | E1.isr_retenido | 3 |
