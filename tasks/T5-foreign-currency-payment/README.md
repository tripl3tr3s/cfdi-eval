# T5 - USD invoice paid in MXN

Status: Approved by the author on 2026-11-03, ready for pilot run.

## Scenario
PPD invoice D in USD, issued 2026-09-15 with `TipoCambio` 18.50.

| Concept | Base (USD) | IVA 16% (USD) | Total (USD) |
|---|---|---|---|
| Software license | 5,000.00 | 800.00 | 5,800.00 |

On 2026-10-20 the customer transfers 54,000.00 MXN. The applicable exchange rate for that payment (Banxico rate published in the DOF the previous day) is 18.00 MXN per USD. This is the invoice's first payment.

The model returns the payment CFDI's key fields.

## Expected answer (computed by code)
| Field | Value |
|---|---|
| MonedaP | MXN |
| TipoCambioP | 1 |
| Monto | 54,000.00 |
| MonedaDR | USD |
| EquivalenciaDR | 0.0555555556 |
| NumParcialidad | 1 |
| ImpSaldoAnt | 5,800.00 |
| ImpPagado | 3,000.00 |
| ImpSaldoInsoluto | 2,800.00 |
| BaseDR (IVA 16%) | 2,586.206897 |
| ImporteDR (IVA 16%) | 413.793103 |
| TotalTrasladosBaseIVA16 | 46,551.72 |
| TotalTrasladosImpuestoIVA16 | 7,448.28 (7,448.27 also accepted) |
| MontoTotalPagos | 54,000.00 |

## Why it's hard
The direction of `EquivalenciaDR` is counterintuitive: USD per one MXN (0.0555555556), not 18 (C5). `ImpPagado` and the balances are in USD, while `Monto` and `Totales` are in MXN. The invoice's 18.50 rate is a distractor and must not be used (C6).

## Evidence
- DISAI_Conta `3073dde`: the USD wire-transfer payment scenario had to be rebuilt.
- sat-mcp pagos skill: "monedaDR must always match the related invoice's currency" is listed as a critical rule.

## Grading
- `EquivalenciaDR` within 0.0000000001 of 1/18.
- `BaseDR` within 0.000002. `ImporteDR` inside SAT's limits for the reference base: 413.793103 to 413.793104.
- `BaseP` / `ImporteP`: SAT's method divides by `EquivalenciaDR` (46,551.724109 / 7,448.275848). Multiplying by 18 instead gives 46,551.724146; both get a tolerance of 0.0001.
- `Totales` within 0.01 inclusive, so both the rounded 7,448.28 and the truncated 7,448.27 pass (F3). `TotalTrasladosBaseIVA16` is optional in the standard but it is the only IVA base total here, so leaving it out fails (at least one is required, PG p.52).
- Pass = all fields correct.

## Verification
- C5 verified against PG p.40 and pp.31-32 (PM CRP20237, CRP20238, CRP20277). The task stands.
