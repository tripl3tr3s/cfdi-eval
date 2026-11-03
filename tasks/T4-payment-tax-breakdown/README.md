# T4 - Taxes inside a partial payment

Status: Approved by the author on 2026-11-03, ready for pilot run.

## Scenario
PPD invoice C in MXN with two concepts at different IVA rates, and one partial payment.

| Concept | Base | IVA rate | IVA |
|---|---|---|---|
| Consulting service | 50,000.00 | 16% | 8,000.00 |
| Printed technical manual | 10,000.00 | 0% | 0.00 |
| **Total** | | | **68,000.00** |

Payment P on 2026-10-14: 25,000.00 MXN by transfer, parcialidad 1.

The model returns the `TrasladosDR` lines, the `ImpuestosP` lines and the `Totales` node.

## Expected answer (computed by code)
Proportion = 25,000 / 68,000 = 0.367647058823...

| Line | BaseDR | ImporteDR |
|---|---|---|
| IVA 16% | 18,382.352941 | 2,941.176471 |
| IVA 0% | 3,676.470588 | 0.000000 |

`ImpuestosP` equals the DR values (MXN, `EquivalenciaDR` = 1).

| Totales | Value |
|---|---|
| TotalTrasladosBaseIVA16 | 18,382.35 |
| TotalTrasladosImpuestoIVA16 | 2,941.18 |
| TotalTrasladosBaseIVA0 | 3,676.47 |
| MontoTotalPagos | 25,000.00 |

Check: 18,382.352941 + 2,941.176471 + 3,676.470588 = 25,000.000000.

## Why it's hard
The tax on a partial payment is a proportion of the whole invoice, applied per rate, at 6 decimals in the DR and P nodes and 2 decimals in Totales (C7, C8, C9, F1). Common errors: applying 16% to the whole payment, dropping the 0% line, rounding to 2 decimals inside the DR node, forgetting the 0% base in Totales.

## Evidence
- sat-mcp `80030c1`: BaseDR/ImporteDR and BaseP/ImporteP had to move from 2 to 6 decimals, and `TotalImpuestosTrasladosP` was never summed. The PAC rejected the payment CFDIs.

## Grading
- `BaseDR` / `BaseP` within 0.000002 of the reference.
- `ImporteDR` / `ImporteP` accepted when inside SAT's limits for the reference base (PT/PM CRP20254, CRP20261: lower limit truncated, upper rounded up): 2,941.176470 to 2,941.176471. For the 0% line the range is exactly 0.
- `Totales` within 0.01 of the reference, inclusive, so both the rounded 2,941.18 and the truncated 2,941.17 pass (F3).
- Partial credit per field. Pass = all fields correct. A missing 0% line fails its fields.

## Verification
- C7 is DERIVED: SAT publishes no formula, only a worked example (PG p.72) and validator limits. The rulebook labels it an eval convention, and a grader test checks that the reference values fall inside the limits.
- C9 verified (PG pp.19-25; PM CRP20267). `TotalTrasladosBaseIVA0` is optional in the standard; the rulebook asks for it explicitly, so it is graded.
