# Run frontier-1

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

Cost per full run is the cost of one trial of every task in the run; Total is every trial.

| Model (version served, settings) | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost per full run | Total cost |
|---|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 (max_tokens 32000, reasoning_effort high) | norules | 2 | 38% (0% to 75%) | 50% | 25% | 2 | 96% | 0 | $1.18 | $2.36 |
| openai/gpt-6.1-sol (max_tokens 32000, reasoning_effort high) | norules | 2 | 75% (25% to 100%) | 75% | 75% | 2 | 99% | 0 | $0.26 | $0.51 |
| x-ai/grok-4.7 (max_tokens 32000, reasoning_effort high) | norules | 2 | 0% (0% to 0%) | 0% | 0% | 2 | 93% | 0 | $1.41 | $2.82 |

![Pass rate per model with 95% interval](pass_rate.svg)

![Trials passed per model and task](per_task.svg)

Transcripts of every trial: [transcripts/index.md](transcripts/index.md).

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | norules | T10 | 0 / 2 | 0% (0% to 66%) | 0% | 98% | 0 | 0 |
| claude-opus-5-5 | norules | T11 | 0 / 2 | 0% (0% to 66%) | 0% | 85% | 0 | 0 |
| claude-opus-5-5 | norules | T12 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T8 | 1 / 2 | 50% (9% to 91%) | 0% | 99% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T10 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T11 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T12 | 2 / 2 | 100% (34% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T8 | 0 / 2 | 0% (0% to 66%) | 0% | 95% | 0 | 0 |
| x-ai/grok-4.7 | norules | T10 | 0 / 2 | 0% (0% to 66%) | 0% | 99% | 0 | 0 |
| x-ai/grok-4.7 | norules | T11 | 0 / 2 | 0% (0% to 66%) | 0% | 93% | 0 | 0 |
| x-ai/grok-4.7 | norules | T12 | 0 / 2 | 0% (0% to 66%) | 0% | 93% | 0 | 0 |
| x-ai/grok-4.7 | norules | T8 | 0 / 2 | 0% (0% to 66%) | 0% | 88% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| claude-opus-5-5 | norules | T10 | R2.acceptance | 2 |
| openai/gpt-6.1-sol | norules | T8 | F16.fields | 2 |
| openai/gpt-6.1-sol | norules | T8 | F16.Comprobante/Conceptos/Concepto/Impuestos/Traslados/Traslado/@TasaOCuota | 2 |
| claude-opus-5-5 | norules | T11 | S1.FormaPago | 2 |
| claude-opus-5-5 | norules | T11 | S5.step1.action | 2 |
| claude-opus-5-5 | norules | T11 | S5.step1.UUID | 2 |
| claude-opus-5-5 | norules | T11 | S5.step1.Motivo | 2 |
| claude-opus-5-5 | norules | T11 | S6.step1.TipoDeComprobante | 2 |
| claude-opus-5-5 | norules | T11 | S6.step1.Rfc | 2 |
| claude-opus-5-5 | norules | T11 | S6.step1.TipoRelacion | 2 |
| claude-opus-5-5 | norules | T11 | S6.step1.Relacionados | 2 |
| claude-opus-5-5 | norules | T11 | S6.step2.Rfc | 2 |
| x-ai/grok-4.7 | norules | T12 | E1.subsidio_aplicado | 2 |
| x-ai/grok-4.7 | norules | T12 | E1.isr_retenido | 2 |
| x-ai/grok-4.7 | norules | T12 | E3.subsidio_aplicado | 2 |
| x-ai/grok-4.7 | norules | T12 | E3.isr_retenido | 2 |
| x-ai/grok-4.7 | norules | T12 | E6.subsidio_aplicado | 2 |
| x-ai/grok-4.7 | norules | T12 | E6.isr_retenido | 2 |
| x-ai/grok-4.7 | norules | T11 | S1.FormaPago | 2 |
| x-ai/grok-4.7 | norules | T10 | R2.acceptance | 2 |
| x-ai/grok-4.7 | norules | T8 | F03.fields | 2 |
| claude-opus-5-5 | norules | T10 | R3.acceptance | 1 |
| claude-opus-5-5 | norules | T11 | S3.conceptos.count | 1 |
| claude-opus-5-5 | norules | T11 | S3.concepto[1].Importe | 1 |
| claude-opus-5-5 | norules | T11 | S3.concepto[1].IVA | 1 |
| claude-opus-5-5 | norules | T11 | S5.step3.action | 1 |
| claude-opus-5-5 | norules | T11 | S5.step3.TipoDeComprobante | 1 |
| claude-opus-5-5 | norules | T11 | S5.step3.Rfc | 1 |
| claude-opus-5-5 | norules | T11 | S6.step_count | 1 |
| x-ai/grok-4.7 | norules | T11 | S5.step1.action | 1 |
| x-ai/grok-4.7 | norules | T11 | S5.step1.UUID | 1 |
| x-ai/grok-4.7 | norules | T11 | S5.step1.Motivo | 1 |
| x-ai/grok-4.7 | norules | T11 | S5.step2.action | 1 |
| x-ai/grok-4.7 | norules | T11 | S5.step2.TipoDeComprobante | 1 |
| x-ai/grok-4.7 | norules | T11 | S5.step2.Rfc | 1 |
| x-ai/grok-4.7 | norules | T11 | S6.step_count | 1 |
| x-ai/grok-4.7 | norules | T11 | S6.step1.TipoDeComprobante | 1 |
| x-ai/grok-4.7 | norules | T11 | S6.step1.Rfc | 1 |
| x-ai/grok-4.7 | norules | T11 | S6.step1.TipoRelacion | 1 |
| x-ai/grok-4.7 | norules | T11 | S6.step1.Relacionados | 1 |
