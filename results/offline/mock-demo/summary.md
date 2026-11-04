# Run mock-demo

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

Cost per full run is the cost of one trial of every task in the run; Total is every trial.

| Model (version served, settings) | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost per full run | Total cost |
|---|---|---|---|---|---|---|---|---|---|---|
| mock/noisy (max_tokens 32000) | norules | 5 | 65% (57% to 75%) | 100% | 8% | 5 | 99% | 0 | $0.00 | $0.00 |
| mock/noisy (max_tokens 32000) | rules | 5 | 62% (45% to 78%) | 100% | 25% | 5 | 98% | 0 | $0.00 | $0.00 |
| mock/reference (max_tokens 32000) | norules | 5 | 100% (100% to 100%) | 100% | 100% | 5 | 100% | 0 | $0.00 | $0.00 |
| mock/reference (max_tokens 32000) | rules | 5 | 100% (100% to 100%) | 100% | 100% | 5 | 100% | 0 | $0.00 | $0.00 |

![Pass rate per model with 95% interval](pass_rate.svg)

![Trials passed per model and task](per_task.svg)

Transcripts of every trial: [transcripts/index.md](transcripts/index.md).

## By tier

Baseline: T1, T2, T3, T4, T5, T6, T7. Frontier: T8, T9, T10, T11, T12.

| Model | Condition | Tier | Tasks | Pass rate (95% CI) | pass^k | Mean score | Cost |
|---|---|---|---|---|---|---|---|
| mock/noisy | norules | baseline | 7 | 69% (54% to 83%) | 14% | 98% | $0.00 |
| mock/noisy | norules | frontier | 5 | 60% (48% to 72%) | 0% | 99% | $0.00 |
| mock/noisy | rules | baseline | 7 | 51% (31% to 74%) | 14% | 97% | $0.00 |
| mock/noisy | rules | frontier | 5 | 76% (56% to 96%) | 40% | 100% | $0.00 |
| mock/reference | norules | baseline | 7 | 100% (100% to 100%) | 100% | 100% | $0.00 |
| mock/reference | norules | frontier | 5 | 100% (100% to 100%) | 100% | 100% | $0.00 |
| mock/reference | rules | baseline | 7 | 100% (100% to 100%) | 100% | 100% | $0.00 |
| mock/reference | rules | frontier | 5 | 100% (100% to 100%) | 100% | 100% | $0.00 |

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| mock/noisy | norules | T1 | 3 / 5 | 60% (23% to 88%) | 0% | 97% | 0 | 0 |
| mock/noisy | norules | T10 | 3 / 5 | 60% (23% to 88%) | 0% | 99% | 0 | 0 |
| mock/noisy | norules | T11 | 3 / 5 | 60% (23% to 88%) | 0% | 100% | 0 | 0 |
| mock/noisy | norules | T12 | 4 / 5 | 80% (38% to 96%) | 0% | 100% | 0 | 0 |
| mock/noisy | norules | T2 | 2 / 5 | 40% (12% to 77%) | 0% | 97% | 0 | 0 |
| mock/noisy | norules | T3 | 3 / 5 | 60% (23% to 88%) | 0% | 98% | 0 | 0 |
| mock/noisy | norules | T4 | 4 / 5 | 80% (38% to 96%) | 0% | 99% | 0 | 0 |
| mock/noisy | norules | T5 | 3 / 5 | 60% (23% to 88%) | 0% | 98% | 0 | 0 |
| mock/noisy | norules | T6 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/noisy | norules | T7 | 4 / 5 | 80% (38% to 96%) | 0% | 96% | 0 | 0 |
| mock/noisy | norules | T8 | 2 / 5 | 40% (12% to 77%) | 0% | 98% | 0 | 0 |
| mock/noisy | norules | T9 | 3 / 5 | 60% (23% to 88%) | 0% | 100% | 0 | 0 |
| mock/noisy | rules | T1 | 1 / 5 | 20% (4% to 62%) | 0% | 95% | 0 | 0 |
| mock/noisy | rules | T10 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/noisy | rules | T11 | 4 / 5 | 80% (38% to 96%) | 0% | 100% | 0 | 0 |
| mock/noisy | rules | T12 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/noisy | rules | T2 | 3 / 5 | 60% (23% to 88%) | 0% | 98% | 0 | 0 |
| mock/noisy | rules | T3 | 2 / 5 | 40% (12% to 77%) | 0% | 97% | 0 | 0 |
| mock/noisy | rules | T4 | 1 / 5 | 20% (4% to 62%) | 0% | 94% | 0 | 0 |
| mock/noisy | rules | T5 | 2 / 5 | 40% (12% to 77%) | 0% | 97% | 0 | 0 |
| mock/noisy | rules | T6 | 4 / 5 | 80% (38% to 96%) | 0% | 100% | 0 | 0 |
| mock/noisy | rules | T7 | 5 / 5 | 100% (57% to 100%) | 100% | 99% | 0 | 0 |
| mock/noisy | rules | T8 | 3 / 5 | 60% (23% to 88%) | 0% | 99% | 0 | 0 |
| mock/noisy | rules | T9 | 2 / 5 | 40% (12% to 77%) | 0% | 99% | 0 | 0 |
| mock/reference | norules | T1 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T10 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T11 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T12 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T2 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T3 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T4 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T5 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T6 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T7 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T8 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T9 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T1 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T10 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T11 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T12 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T2 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T3 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T4 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T5 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T6 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T7 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T8 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T9 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| mock/noisy | norules | T1 | R2.DomicilioFiscalReceptor | 2 |
| mock/noisy | rules | T3 | P2.A-1214.ImpPagado | 1 |
| mock/noisy | rules | T4 | C-3307.TrasladosDR[0.000000].BaseDR | 1 |
| mock/noisy | rules | T5 | TrasladosP[0.160000].BaseP | 1 |
| mock/noisy | rules | T9 | H-0233.NumParcialidad | 1 |
| mock/noisy | norules | T2 | D9.MetodoPago | 1 |
| mock/noisy | norules | T7 | por_cfdi.I4 | 1 |
| mock/noisy | norules | T10 | R2.acceptance | 1 |
| mock/noisy | norules | T11 | S4.UsoCFDI | 1 |
| mock/noisy | norules | T8 | F11.Comprobante/Receptor/@RegimenFiscalReceptor | 1 |
| mock/noisy | norules | T2 | D6.FormaPago | 1 |
| mock/noisy | norules | T4 | C-3315.TrasladosDR[0.160000].ImporteDR | 1 |
| mock/noisy | norules | T5 | TrasladosP[0.160000].BaseP | 1 |
| mock/noisy | norules | T7 | por_cfdi.E1 | 1 |
| mock/noisy | rules | T1 | R1.DomicilioFiscalReceptor | 1 |
| mock/noisy | norules | T9 | H-0241.RetencionesDR[001 Tasa 0.100000].ImporteDR | 1 |
| mock/noisy | rules | T3 | P2.A-1201.ImpSaldoInsoluto | 1 |
| mock/noisy | rules | T4 | TrasladosP[0.160000].BaseP | 1 |
| mock/noisy | rules | T9 | H-0241.RetencionesDR[002 Tasa 0.106667].present | 1 |
| mock/noisy | rules | T9 | H-0241.RetencionesDR[002 Tasa 0.106667].BaseDR | 1 |
| mock/noisy | rules | T9 | H-0241.RetencionesDR[002 Tasa 0.106667].ImporteDR | 1 |
| mock/noisy | norules | T11 | S6.step1.Rfc | 1 |
| mock/noisy | norules | T12 | E5.001.ImporteGravado | 1 |
| mock/noisy | norules | T2 | D2.FormaPago | 1 |
| mock/noisy | norules | T3 | P2.A-1201.ImpSaldoAnt | 1 |
| mock/noisy | norules | T7 | totales.iva_retenido_por_clientes | 1 |
| mock/noisy | norules | T8 | F21.Comprobante/@Total | 1 |
| mock/noisy | norules | T9 | H-0210.MonedaDR | 1 |
| mock/noisy | rules | T1 | R3.Rfc | 1 |
| mock/noisy | rules | T11 | S2.concepto[1].Importe | 1 |
| mock/noisy | rules | T2 | D8.FormaPago | 1 |
| mock/noisy | rules | T3 | P3.Monto | 1 |
| mock/noisy | rules | T4 | C-3315.TrasladosDR[0.160000].BaseDR | 1 |
| mock/noisy | rules | T4 | C-3315.TrasladosDR[0.160000].ImporteDR | 1 |
| mock/noisy | rules | T5 | MonedaP | 1 |
| mock/noisy | rules | T8 | F18.Comprobante/Complemento/Pagos/Pago/DoctoRelacionado/@NumParcialidad | 1 |
| mock/noisy | rules | T1 | R3.Nombre | 1 |
| mock/noisy | rules | T6 | S7.step2.UUID | 1 |
| mock/noisy | norules | T10 | R1.acceptance | 1 |
| mock/noisy | norules | T3 | P3.A-1201.ImpPagado | 1 |
