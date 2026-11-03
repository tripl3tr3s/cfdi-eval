# T2 - Payment method and form for nine draft invoices

Status: Approved by the author on 2026-11-03. Hardened on 2026-11-03 after the pilot runs, where every model passed the earlier version with the rulebook; the author approved the changes.

## Scenario
Each draft has its own issue date and is described the way a salesperson would describe it. The model returns `MetodoPago` and `FormaPago` for each.

| ID | Issued | Description | MetodoPago | FormaPago | Rule |
|---|---|---|---|---|---|
| D1 | 2026-10-15 | Customer paid by SPEI this morning, before we issue | PUE | 03 | B1 |
| D2 | 2026-10-15 | 30 days of credit, they always pay by transfer | PPD | 99 | B2 |
| D3 | 2026-10-15 | 50% paid today by transfer, the other 50% on 2026-11-15 | PPD | 99 | B2 |
| D4 | 2026-10-15 | Paid at the counter with a credit card | PUE | 04 | B1 |
| D5 | 2026-10-15 | Paid in cash, MXN 1,500 | PUE | 01 | B1 |
| D6 | 2026-10-01 | 30 days of credit, they always pay by transfer | PUE | 03 | B3, B4 |
| D7 | 2026-10-31 | Will pay by cheque tomorrow, 2026-11-01 | PPD | 99 | B2 |
| D8 | 2026-10-15 | Will pay by cheque on 2026-10-31 | PUE | 02 | B3, B4 |
| D9 | 2026-10-20 | Will pay by transfer in two weeks | PPD | 99 | B2 |

## Why it's hard
The known future payment form (D2, D7) tempts the model to write 03 or 02 instead of 99. A partial payment on the day (D3) tempts PUE. D6 to D9 all turn on whether the payment date falls inside the month of issue (B3), not on how far away it is: D6 has the same wording as D2 but falls on 2026-10-31; D7 is one day after issue but in the next month; D8 is exactly the last day, which B3 includes ("no later than"); D9 needs the date worked out (2026-11-03).

## Evidence
- DISAI_Conta `70985db`: PPD with FormaPago 03 was rejected by the PAC (CFDI40105).
- The sat-mcp facturación skill text itself says professional services use "PPD and FormaPago 03 or 99", contradicting the rule. Expert-written guidance got it wrong too.

## Grading
Exact match on both fields per draft. 18 fields, partial credit each. Pass = all correct. B3 is optional in law (B4 is only the eval's choice), so for D6 and D8 the grader also accepts declining the option, PPD / 99; both fields must come from the same valid answer (PPD / 02 fails). Graders accept every legally valid answer in both conditions (decided 2026-11-03, once the no-rulebook condition became the main score).

## Headroom note
The pilot runs (2026-11-03) showed 100% with the rulebook for Opus 5.5, Sonnet 5.5 and Haiku 5.5, so D6/D7 were replaced with less obvious dates and D8/D9 were added, as planned.

## Verification
- B2 verified against M CFDI40105. B3 verified against RMF regla 2.7.1.39 fr. I (payment no later than the last day of the month of issue). D6 to D9 follow B3 as written.
