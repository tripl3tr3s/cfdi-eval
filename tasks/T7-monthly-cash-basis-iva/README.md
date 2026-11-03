# T7 - Capstone: one month's IVA on a cash basis

Status: Approved by the author on 2026-11-03, ready for pilot run.

## Scenario
Taxpayer: ROBERTO LUNA ESCALANTE, persona física, régimen 612 (actividades empresariales y profesionales), IT consultant. Period: October 2026. The model receives the month's CFDI XMLs (issued and received), the payment complements, a bank-statement excerpt and the SAT status of each CFDI, and returns the monthly IVA computation.

### Issued CFDIs
| ID | Detail | Effect in October |
|---|---|---|
| I1 | PUE 2026-10-03, professional fees to a persona moral: 20,000.00 + IVA 3,200.00, IVA withheld 2,133.33, ISR withheld 2,000.00, total 19,066.67, paid same day | IVA 3,200.00; withheld 2,133.33 |
| I2 | PPD 2026-09-22 to a persona física: 30,000.00 + 4,800.00 = 34,800.00; payment complement 2026-10-10 for 17,400.00 | IVA 2,400.00 |
| I3 | PPD 2026-10-18 to a persona moral: 40,000.00 + 6,400.00 with withholdings, not paid in October | 0 |
| I4 | PPD 2026-09-10 in USD to a persona física: 2,000.00 + 320.00 = 2,320.00 USD, TipoCambio 18.50; paid in full 2026-10-21 with 41,760.00 MXN (applicable rate 18.00: Banxico rate published in the DOF the previous day) | IVA 5,760.00 (not 5,920.00) |
| I5 | PUE 2026-10-12 to a persona física: 10,000.00 + 1,600.00; cancelled 2026-10-13, reason 01 | 0 |
| I6 | PUE 2026-10-12, replaces I5 (TipoRelacion 04): 10,000.00 + 1,600.00, paid | IVA 1,600.00 |
| E1 | Egreso 2026-10-25, TipoRelacion 01 to I6: discount 1,000.00 + 160.00, refunded same day | IVA -160.00 |

### Received CFDIs (expenses)
| ID | Detail | Effect in October |
|---|---|---|
| G1 | Office rent from a persona física, PUE 2026-10-01: 15,000.00 + 2,400.00, paid by transfer | Creditable 2,400.00 |
| G2 | Laptop, PPD received 2026-09-28: 25,000.00 + 4,000.00; paid in full 2026-10-15 with payment complement | Creditable 4,000.00 |
| G3 | Software subscription, PPD received 2026-10-20: 18,000.00 + 2,880.00, unpaid | 0 |
| G4 | Fuel, PUE 2026-10-09: 1,800.00 + 288.00, paid in cash | 0 (not deductible, E3) |
| G5 | Stationery, PUE 2026-10-11: 500.00 + 80.00, paid by debit card | Creditable 80.00 |

## Expected answer (computed by code)
| Field | Value |
|---|---|
| iva_trasladado_cobrado | 12,800.00 |
| iva_retenido_por_clientes | 2,133.33 |
| iva_acreditable | 6,480.00 |
| iva_a_cargo | 4,186.67 |
| iva_a_favor | 0.00 |

The model also returns, per CFDI, the IVA amount it counted in October. That table is graded for partial credit and used to explain each failure.

## Why it's hard
Each line needs a different rule, and they interact: issue date vs payment date (I2, I3, G2, G3), the payment's exchange rate instead of the invoice's (I4), a cancelled invoice with its replacement (I5, I6), a credit note (E1), withholdings that reduce the IVA payable without reducing IVA trasladado (I1), and an expense whose IVA is lost because of how it was paid (G4). A single miss changes the final number.

## Evidence
- Computing this month is the core job DISAI_Conta automates for accountants.
- Each trap repeats a failure covered by T1 to T6, now combined across about 12 documents.

## Grading
Five totals within 0.01; pass = all five correct. Per-CFDI table: partial credit per line, used for the failure analysis.

## Verification
- E3: fuel paid in cash is non-deductible at any amount (LISR 27-III, verified). G4 does not depend on whether the 2,000.00 limit includes IVA (open item 9b).
- E6: DERIVED from LIVA 1-B and CFF art. 20. The task states the rate, so the model only has to pick the payment's rate over the invoice's.
- E7: I1 shows the withheld amounts in its retention lines (TasaOCuota 0.106667 IVA, 0.100000 ISR, both valid in c_TasaOCuota), so the model reads them instead of deriving the two-thirds rule (open item 11b).

## Open questions for the author
- Confirm that IVA retenido is subtracted this way in the persona física's monthly IVA computation (E7, E8).
- Whether I3's withholdings matter at all in October (expected: no, since nothing was paid).
