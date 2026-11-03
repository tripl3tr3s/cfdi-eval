# Run mock-demo

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

| Model | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost |
|---|---|---|---|---|---|---|---|---|---|
| mock/noisy | norules | 5 | 69% (54% to 83%) | 100% | 14% | 5 | 98% | 0 | $0.00 |
| mock/noisy | rules | 5 | 51% (31% to 74%) | 100% | 14% | 5 | 97% | 0 | $0.00 |
| mock/reference | norules | 5 | 100% (100% to 100%) | 100% | 100% | 5 | 100% | 0 | $0.00 |
| mock/reference | rules | 5 | 100% (100% to 100%) | 100% | 100% | 5 | 100% | 0 | $0.00 |

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| mock/noisy | norules | T1 | 3 / 5 | 60% (23% to 88%) | 0% | 97% | 0 | 0 |
| mock/noisy | norules | T2 | 2 / 5 | 40% (12% to 77%) | 0% | 97% | 0 | 0 |
| mock/noisy | norules | T3 | 3 / 5 | 60% (23% to 88%) | 0% | 98% | 0 | 0 |
| mock/noisy | norules | T4 | 4 / 5 | 80% (38% to 96%) | 0% | 99% | 0 | 0 |
| mock/noisy | norules | T5 | 3 / 5 | 60% (23% to 88%) | 0% | 98% | 0 | 0 |
| mock/noisy | norules | T6 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/noisy | norules | T7 | 4 / 5 | 80% (38% to 96%) | 0% | 96% | 0 | 0 |
| mock/noisy | rules | T1 | 1 / 5 | 20% (4% to 62%) | 0% | 95% | 0 | 0 |
| mock/noisy | rules | T2 | 3 / 5 | 60% (23% to 88%) | 0% | 98% | 0 | 0 |
| mock/noisy | rules | T3 | 2 / 5 | 40% (12% to 77%) | 0% | 97% | 0 | 0 |
| mock/noisy | rules | T4 | 1 / 5 | 20% (4% to 62%) | 0% | 94% | 0 | 0 |
| mock/noisy | rules | T5 | 2 / 5 | 40% (12% to 77%) | 0% | 97% | 0 | 0 |
| mock/noisy | rules | T6 | 4 / 5 | 80% (38% to 96%) | 0% | 100% | 0 | 0 |
| mock/noisy | rules | T7 | 5 / 5 | 100% (57% to 100%) | 100% | 99% | 0 | 0 |
| mock/reference | norules | T1 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T2 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T3 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T4 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T5 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T6 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | norules | T7 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T1 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T2 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T3 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T4 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T5 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T6 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |
| mock/reference | rules | T7 | 5 / 5 | 100% (57% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| mock/noisy | norules | T1 | R2.DomicilioFiscalReceptor | 2 |
| mock/noisy | rules | T3 | P2.A-1214.ImpPagado | 1 |
| mock/noisy | rules | T5 | TrasladosP[0.160000].BaseP | 1 |
| mock/noisy | rules | T4 | C-3307.TrasladosDR[0.000000].BaseDR | 1 |
| mock/noisy | norules | T2 | D9.MetodoPago | 1 |
| mock/noisy | norules | T7 | por_cfdi.I4 | 1 |
| mock/noisy | norules | T2 | D6.FormaPago | 1 |
| mock/noisy | norules | T4 | C-3315.TrasladosDR[0.160000].ImporteDR | 1 |
| mock/noisy | norules | T5 | TrasladosP[0.160000].BaseP | 1 |
| mock/noisy | norules | T7 | por_cfdi.E1 | 1 |
| mock/noisy | rules | T1 | R1.DomicilioFiscalReceptor | 1 |
| mock/noisy | rules | T3 | P2.A-1201.ImpSaldoInsoluto | 1 |
| mock/noisy | rules | T4 | TrasladosP[0.160000].BaseP | 1 |
| mock/noisy | norules | T2 | D2.FormaPago | 1 |
| mock/noisy | norules | T3 | P2.A-1201.ImpSaldoAnt | 1 |
| mock/noisy | norules | T7 | totales.iva_retenido_por_clientes | 1 |
| mock/noisy | rules | T1 | R3.Rfc | 1 |
| mock/noisy | rules | T2 | D8.FormaPago | 1 |
| mock/noisy | rules | T3 | P3.Monto | 1 |
| mock/noisy | rules | T4 | C-3315.TrasladosDR[0.160000].BaseDR | 1 |
| mock/noisy | rules | T4 | C-3315.TrasladosDR[0.160000].ImporteDR | 1 |
| mock/noisy | rules | T5 | MonedaP | 1 |
| mock/noisy | rules | T1 | R3.Nombre | 1 |
| mock/noisy | rules | T6 | S7.step2.UUID | 1 |
| mock/noisy | norules | T3 | P3.A-1201.ImpPagado | 1 |
| mock/noisy | norules | T5 | Totales.TotalTrasladosBaseIVA16 | 1 |
| mock/noisy | rules | T1 | R1.UsoCFDI | 1 |
| mock/noisy | rules | T2 | D2.FormaPago | 1 |
| mock/noisy | rules | T4 | TrasladosP[0.000000].BaseP | 1 |
| mock/noisy | rules | T4 | TrasladosP[0.000000].ImporteP | 1 |
| mock/noisy | rules | T5 | EquivalenciaDR | 1 |
| mock/noisy | rules | T7 | por_cfdi.G1 | 1 |
