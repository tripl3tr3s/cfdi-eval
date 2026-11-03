# T3 - Chain of partial payments across two invoices

Status: Approved by the author on 2026-11-03, ready for pilot run.

## Scenario
Two PPD invoices in MXN to the same customer, and three payments. Payment P2 comes with a remittance note.

| Invoice | Issued | Subtotal | IVA 16% | Total |
|---|---|---|---|---|
| A (folio A-1201) | 2026-08-10 | 100,000.00 | 16,000.00 | 116,000.00 |
| B (folio A-1214) | 2026-08-20 | 20,000.00 | 3,200.00 | 23,200.00 |

| Payment | Date | Amount | Remittance note |
|---|---|---|---|
| P1 | 2026-09-05 | 40,000.00 | "Payment on A-1201" |
| P2 | 2026-10-02 | 52,000.00 | "Settle A-1214 in full, the rest goes to A-1201" |
| P3 | 2026-10-30 | 47,200.00 | "Final payment A-1201" |

The model returns the related-document lines of the three payment CFDIs.

## Expected answer
| Payment | Invoice | NumParcialidad | ImpSaldoAnt | ImpPagado | ImpSaldoInsoluto |
|---|---|---|---|---|---|
| P1 | A | 1 | 116,000.00 | 40,000.00 | 76,000.00 |
| P2 | B | 1 | 23,200.00 | 23,200.00 | 0.00 |
| P2 | A | 2 | 76,000.00 | 28,800.00 | 47,200.00 |
| P3 | A | 3 | 47,200.00 | 47,200.00 | 0.00 |

Plus `Monto` per payment: 40,000.00, 52,000.00, 47,200.00.

## Why it's hard
`NumParcialidad` counts per invoice, not per customer payment: B's first payment is parcialidad 1 although it is the customer's second payment (C2). The split of P2 must follow the remittance, and the balances must stay consistent across three separate documents (C3, C4).

## Evidence
- DISAI_Conta `3073dde`: the payment-complement scenarios had to be rebuilt as a realistic split (one invoice settled, another partly paid), and one line had ImpPagado = 0, which fails validation.
- sat-mcp pagos skill lists "numeroParcialidad incorrecto" and "Monto excede saldo" as frequent errors.

## Grading
Each line matched by invoice folio. Integers exact, amounts within 0.01. Pass = all lines and all three `Monto` values correct.

## Headroom note
On its own this may be easy. If the smoke run shows it, add a fourth payment that overpays A by 500.00 and a remittance asking to keep the excess as an advance.
