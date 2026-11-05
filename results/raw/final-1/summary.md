# Run final-1

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

Cost per full run is the cost of one trial of every task in the run; Total is every trial.

| Model (version served, settings) | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost per full run | Total cost |
|---|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 (max_tokens 32000, reasoning_effort high) | norules | 3 | 53% (20% to 80%) | 80% | 20% | 3 | 96% | 0 | $1.28 | $3.83 |
| claude-opus-5-5 (max_tokens 32000, reasoning_effort high) | rules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $1.15 | $1.15 |
| claude-sonnet-5-5 (max_tokens 32000, reasoning_effort high) | norules | 3 | 7% (0% to 20%) | 20% | 0% | 3 | 92% | 0 | $0.56 | $1.68 |
| claude-sonnet-5-5 (max_tokens 32000, reasoning_effort high) | rules | 1 | 80% (40% to 100%) | 80% | 80% | 1 | 100% | 0 | $0.58 | $0.58 |
| deepseek/deepseek-v4-pro-0813 (max_tokens 32000, reasoning_effort high) | norules | 3 | 0% (0% to 0%) | 0% | 0% | 3 | 0% | 0 | $0.33 | $0.98 |
| openai/gpt-6.1-sol (max_tokens 32000, reasoning_effort high) | norules | 3 | 80% (40% to 100%) | 80% | 80% | 3 | 99% | 0 | $0.34 | $1.03 |
| openai/gpt-6.1-sol (max_tokens 32000, reasoning_effort high) | rules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $0.29 | $0.29 |
| x-ai/grok-4.7 (max_tokens 32000, reasoning_effort high) | norules | 3 | 20% (0% to 60%) | 20% | 20% | 3 | 95% | 0 | $1.72 | $5.16 |
| x-ai/grok-4.7 (max_tokens 32000, reasoning_effort high) | rules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $1.01 | $1.01 |

![Pass rate per model with 95% interval](pass_rate.svg)

![Trials passed per model and task](per_task.svg)

Transcripts of every trial: [transcripts/index.md](transcripts/index.md).

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | norules | T10 | 2 / 3 | 67% (21% to 94%) | 0% | 98% | 0 | 0 |
| claude-opus-5-5 | norules | T11 | 0 / 3 | 0% (0% to 56%) | 0% | 85% | 0 | 0 |
| claude-opus-5-5 | norules | T12 | 3 / 3 | 100% (44% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T8 | 2 / 3 | 67% (21% to 94%) | 0% | 99% | 0 | 0 |
| claude-opus-5-5 | norules | T9 | 1 / 3 | 33% (6% to 79%) | 0% | 99% | 0 | 0 |
| claude-opus-5-5 | rules | T10 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T11 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T12 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T8 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | rules | T9 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | norules | T10 | 0 / 3 | 0% (0% to 56%) | 0% | 93% | 0 | 0 |
| claude-sonnet-5-5 | norules | T11 | 0 / 3 | 0% (0% to 56%) | 0% | 90% | 0 | 0 |
| claude-sonnet-5-5 | norules | T12 | 0 / 3 | 0% (0% to 56%) | 0% | 94% | 0 | 0 |
| claude-sonnet-5-5 | norules | T8 | 0 / 3 | 0% (0% to 56%) | 0% | 88% | 0 | 0 |
| claude-sonnet-5-5 | norules | T9 | 1 / 3 | 33% (6% to 79%) | 0% | 94% | 0 | 0 |
| claude-sonnet-5-5 | rules | T10 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T11 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T12 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T8 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-sonnet-5-5 | rules | T9 | 0 / 1 | 0% (0% to 79%) | 0% | 98% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T10 | 0 / 3 | 0% (0% to 56%) | 0% | 0% | 3 | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T11 | 0 / 3 | 0% (0% to 56%) | 0% | 0% | 3 | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T12 | 0 / 3 | 0% (0% to 56%) | 0% | 0% | 3 | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T8 | 0 / 3 | 0% (0% to 56%) | 0% | 0% | 3 | 3 |
| deepseek/deepseek-v4-pro-0813 | norules | T9 | 0 / 3 | 0% (0% to 56%) | 0% | 0% | 3 | 3 |
| openai/gpt-6.1-sol | norules | T10 | 3 / 3 | 100% (44% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T11 | 3 / 3 | 100% (44% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T12 | 3 / 3 | 100% (44% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T8 | 0 / 3 | 0% (0% to 56%) | 0% | 95% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T9 | 3 / 3 | 100% (44% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | rules | T10 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | rules | T11 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | rules | T12 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | rules | T8 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | rules | T9 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T10 | 0 / 3 | 0% (0% to 56%) | 0% | 95% | 0 | 0 |
| x-ai/grok-4.7 | norules | T11 | 0 / 3 | 0% (0% to 56%) | 0% | 91% | 0 | 0 |
| x-ai/grok-4.7 | norules | T12 | 0 / 3 | 0% (0% to 56%) | 0% | 93% | 0 | 0 |
| x-ai/grok-4.7 | norules | T8 | 0 / 3 | 0% (0% to 56%) | 0% | 95% | 0 | 0 |
| x-ai/grok-4.7 | norules | T9 | 3 / 3 | 100% (44% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | rules | T10 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | rules | T11 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | rules | T12 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | rules | T8 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | rules | T9 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| claude-sonnet-5-5 | norules | T8 | F03.fields | 3 |
| claude-sonnet-5-5 | norules | T8 | F19.fields | 3 |
| claude-sonnet-5-5 | norules | T8 | F19.Comprobante/Complemento/Pagos/Pago/DoctoRelacionado/@EquivalenciaDR | 3 |
| claude-sonnet-5-5 | norules | T10 | R2.acceptance | 3 |
| claude-sonnet-5-5 | norules | T10 | R4.acceptance | 3 |
| claude-sonnet-5-5 | norules | T10 | R7.acceptance | 3 |
| claude-sonnet-5-5 | norules | T10 | R9.acceptance | 3 |
| claude-sonnet-5-5 | norules | T10 | R12.acceptance | 3 |
| claude-sonnet-5-5 | norules | T11 | S1.FormaPago | 3 |
| claude-sonnet-5-5 | norules | T11 | S6.step_count | 3 |
| claude-sonnet-5-5 | norules | T11 | S6.step1.TipoDeComprobante | 3 |
| claude-sonnet-5-5 | norules | T11 | S6.step1.TipoRelacion | 3 |
| claude-sonnet-5-5 | norules | T12 | E3.subsidio_en_efectivo | 3 |
| openai/gpt-6.1-sol | norules | T8 | F16.fields | 3 |
| openai/gpt-6.1-sol | norules | T8 | F16.Comprobante/Conceptos/Concepto/Impuestos/Traslados/Traslado/@TasaOCuota | 3 |
| claude-opus-5-5 | norules | T11 | S1.FormaPago | 3 |
| claude-opus-5-5 | norules | T11 | S3.conceptos.count | 3 |
| claude-opus-5-5 | norules | T11 | S3.concepto[1].Importe | 3 |
| claude-opus-5-5 | norules | T11 | S3.concepto[1].IVA | 3 |
| claude-opus-5-5 | norules | T11 | S6.step1.TipoDeComprobante | 3 |
| claude-opus-5-5 | norules | T11 | S6.step1.Rfc | 3 |
| claude-opus-5-5 | norules | T11 | S6.step1.TipoRelacion | 3 |
| claude-opus-5-5 | norules | T11 | S6.step1.Relacionados | 3 |
| claude-opus-5-5 | norules | T11 | S6.step2.TipoDeComprobante | 3 |
| claude-opus-5-5 | norules | T11 | S6.step2.Rfc | 3 |
| x-ai/grok-4.7 | norules | T8 | F03.fields | 3 |
| x-ai/grok-4.7 | norules | T11 | S1.FormaPago | 3 |
| x-ai/grok-4.7 | norules | T10 | R2.acceptance | 3 |
| x-ai/grok-4.7 | norules | T12 | E1.subsidio_aplicado | 3 |
| x-ai/grok-4.7 | norules | T12 | E1.isr_retenido | 3 |
| x-ai/grok-4.7 | norules | T12 | E3.subsidio_aplicado | 3 |
| x-ai/grok-4.7 | norules | T12 | E3.isr_retenido | 3 |
| x-ai/grok-4.7 | norules | T12 | E6.subsidio_aplicado | 3 |
| x-ai/grok-4.7 | norules | T12 | E6.isr_retenido | 3 |
| claude-opus-5-5 | norules | T9 | TrasladosP[002 Tasa 0.000000].BaseP | 2 |
| claude-sonnet-5-5 | norules | T8 | F22.issued_late | 2 |
| claude-sonnet-5-5 | norules | T9 | H-0210.RetencionesDR[002 Tasa 0.106667].ImporteDR | 2 |
| claude-sonnet-5-5 | norules | T11 | S5.step1.action | 2 |
| claude-sonnet-5-5 | norules | T11 | S5.step1.UUID | 2 |
| claude-sonnet-5-5 | norules | T11 | S5.step1.Motivo | 2 |
