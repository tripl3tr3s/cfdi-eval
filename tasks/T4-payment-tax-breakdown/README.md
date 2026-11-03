# T4 - Taxes inside a payment that covers two invoices

Status: Approved by the author on 2026-11-03. Hardened on 2026-11-03 after the pilot runs, where every model passed the earlier version with the rulebook; the author approved the changes.

## Scenario
Two PPD invoices in MXN to the same customer, and one payment that covers both.

| Invoice | Concept | Base | IVA rate | IVA | Total |
|---|---|---|---|---|---|
| C-3307 (2026-09-10) | Consulting service | 50,000.00 | 16% | 8,000.00 | |
| | Printed technical manual | 10,000.00 | 0% | 0.00 | 68,000.00 |
| C-3315 (2026-10-01) | Pump calibration | 20,000.00 | 16% | 3,200.00 | 23,200.00 |

C-3307 already received 30,000.00 on 2026-09-25 (its payment CFDI is in the inputs; balance 38,000.00). Payment P on 2026-10-14: 48,200.00 MXN by transfer, with the note "Settle C-3315 in full; the rest goes to C-3307". So 23,200.00 goes to C-3315 (parcialidad 1) and 25,000.00 to C-3307 (parcialidad 2).

The model returns the `TrasladosDR` lines of each related invoice, the `ImpuestosP` lines and the `Totales` node.

## Expected answer (computed by code)
C-3307: proportion = 25,000 / 68,000 (the invoice total, not the 38,000 balance) = 0.367647058823...

| Invoice | Line | BaseDR | ImporteDR |
|---|---|---|---|
| C-3315 | IVA 16% | 20,000.000000 | 3,200.000000 |
| C-3307 | IVA 16% | 18,382.352941 | 2,941.176471 |
| C-3307 | IVA 0% | 3,676.470588 | 0.000000 |

`ImpuestosP` adds the DR lines by rate (MXN, `EquivalenciaDR` = 1):

| Line | BaseP | ImporteP |
|---|---|---|
| IVA 16% | 38,382.352941 | 6,141.176471 |
| IVA 0% | 3,676.470588 | 0.000000 |

| Totales | Value |
|---|---|
| TotalTrasladosBaseIVA16 | 38,382.35 |
| TotalTrasladosImpuestoIVA16 | 6,141.18 |
| TotalTrasladosBaseIVA0 | 3,676.47 |
| MontoTotalPagos | 48,200.00 |

Check: 38,382.352941 + 6,141.176471 + 3,676.470588 = 48,200.000000.

## Why it's hard
The tax on a partial payment is a proportion of the whole invoice, applied per rate, at 6 decimals in the DR and P nodes and 2 decimals in Totales (C7, C8, C9, F1). The earlier payment puts the balance (38,000) next to the total (68,000), and the proportion must use the total; using the balance gives an IVA of 5,263.16 instead of 2,941.18. The P node must add both invoices by rate, while the 0% line comes from only one of them. Common errors: applying 16% to the whole payment, using the balance, dropping the 0% line, not combining the P lines, rounding to 2 decimals inside the DR node, forgetting the 0% base in Totales.

## Evidence
- sat-mcp `80030c1`: BaseDR/ImporteDR and BaseP/ImporteP had to move from 2 to 6 decimals, and `TotalImpuestosTrasladosP` was never summed. The PAC rejected the payment CFDIs.

## Grading
- One `documentos` entry per related invoice, matched by folio; the number of entries is checked.
- `BaseDR` / `BaseP` within 0.000002 of the reference.
- `ImporteDR` / `ImporteP` accepted when inside SAT's limits for the reference base (PT/PM CRP20254, CRP20261: lower limit truncated, upper rounded up), for example 2,941.176470 to 2,941.176471 for C-3307 at 16%. For 0% lines the range is exactly 0.
- `Totales` within 0.01 of the reference, inclusive, so both the rounded 6,141.18 and the truncated 6,141.17 pass (F3).
- `TotalTrasladosBaseIVA16` and `TotalTrasladosBaseIVA0` are optional in the standard (PG pp.22-24: "se puede registrar") but at least one must be present when the payment carries IVA (PG p.52, BaseP). A total that is left out is not graded; one that is given must be correct; leaving out both fails.
- Partial credit per field. Pass = all fields correct. A missing entry or line fails its fields.
- Graders accept every legally valid answer in both conditions (decided 2026-11-03, once the no-rulebook condition became the main score).

## Verification
- C7 is DERIVED: SAT publishes no formula, only a worked example (PG p.72) and validator limits. The rulebook labels it an eval convention, and a grader test checks that the reference values fall inside the limits.
- C9 verified (PG pp.19-25; PM CRP20267). `TotalTrasladosBaseIVA0` is optional in the standard; the rulebook asks for it explicitly, so it is graded.
