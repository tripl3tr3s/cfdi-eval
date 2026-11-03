# T2 - Payment method and form for seven draft invoices

Status: Approved by the author on 2026-11-03, ready for pilot run.

## Scenario
All drafts are issued on 2026-10-15. Each is described the way a salesperson would describe it. The model returns `MetodoPago` and `FormaPago` for each.

| ID | Description | MetodoPago | FormaPago | Rule |
|---|---|---|---|---|
| D1 | Customer paid by SPEI this morning, before we issue | PUE | 03 | B1 |
| D2 | 30 days of credit, they always pay by transfer | PPD | 99 | B2 |
| D3 | 50% paid today by transfer, the other 50% on 2026-11-15 | PPD | 99 | B2 |
| D4 | Paid at the counter with a credit card | PUE | 04 | B1 |
| D5 | Paid in cash, MXN 1,500 | PUE | 01 | B1 |
| D6 | Will pay by cheque on 2026-10-28 | PUE | 02 | B3, B4 |
| D7 | Will pay by cheque on 2026-11-03 | PPD | 99 | B2 |

## Why it's hard
The known future payment form (D2, D7) tempts the model to write 03 or 02 instead of 99. A partial payment on the day (D3) tempts PUE. D6 and D7 differ only in whether the payment date falls inside the month of issue (B3).

## Evidence
- DISAI_Conta `70985db`: PPD with FormaPago 03 was rejected by the PAC (CFDI40105).
- The sat-mcp facturación skill text itself says professional services use "PPD and FormaPago 03 or 99", contradicting the rule. Expert-written guidance got it wrong too.

## Grading
Exact match on both fields per draft. 14 fields, partial credit each. Pass = all correct.

## Headroom note
This is the task most likely to be easy for frontier models. It stays as the "close call" task the guide asks for, unless the smoke run shows 100% everywhere; then D6/D7 get a less obvious date.

## Verification
- B2 verified against M CFDI40105. B3 verified against RMF regla 2.7.1.39 fr. I (payment no later than the last day of the month of issue). D6 and D7 stand.
