# T6 - Related CFDIs for seven business situations

Status: Approved by the author on 2026-11-03. Hardened on 2026-11-03 after the pilot runs, where every model passed the earlier version with the rulebook; the author approved the changes.

## Scenario
The issuer has these existing CFDIs (UUIDs shortened here; the task uses full synthetic UUIDs):

| CFDI | Type | Detail |
|---|---|---|
| UUID-E | Ingreso, PUE | 10 pumps sold on 2026-10-05 |
| UUID-F | Ingreso, PUE | Service invoice with UsoCFDI G01 by mistake; the customer needs G03 |
| UUID-G | Ingreso, PUE | Issued 2026-10-25; the sale fell through, nothing was delivered or paid |
| UUID-H | Ingreso, PUE, FormaPago 02 | Issued unpaid on 2026-10-15 under the same-month option (B3); cheque promised by 2026-10-31 |
| UUID-J | Ingreso, PUE, FormaPago 02 | Same as UUID-H |

Situations:

1. The customer returns 2 of the 10 pumps from UUID-E.
2. The customer of UUID-E gets a 5% volume rebate after the sale.
3. Fix UUID-F's use of CFDI.
4. A customer paid a 50% advance on 2026-10-01 by transfer for a machine delivered and paid in full on 2026-10-20. No CFDI has been issued yet.
5. Undo UUID-G.
6. On 2026-11-01 the customer of UUID-H has paid nothing and has not said when it will pay.
7. The customer of UUID-J paid in full on 2026-10-28, by transfer instead of cheque.

For each situation the model returns the ordered list of CFDIs to issue and cancellations to perform, with `TipoDeComprobante`, `TipoRelacion` and which document it points to, `MetodoPago` and `FormaPago` where relevant, and the cancellation reason.

## Expected answer
| # | Steps |
|---|---|
| 1 | Egreso, TipoRelacion 03, related UUID-E |
| 2 | Egreso, TipoRelacion 01, related UUID-E |
| 3 | (a) New ingreso with UsoCFDI G03, TipoRelacion 04, related UUID-F; (b) cancel UUID-F, reason 01, FolioSustitucion = UUID of (a) |
| 4 | (a) Ingreso for the advance, PUE, FormaPago 03, ClaveProdServ 84111506, no related CFDI; (b) Ingreso for the full price, TipoRelacion 07, related (a); (c) Egreso for the advance amount, TipoRelacion 07, related (b), FormaPago 30, MetodoPago PUE, concept 84111506 / 1 / ACT / "Aplicación de anticipo" |
| 5 | Cancel UUID-G, reason 03, no replacement |
| 6 | (a) New ingreso, TipoRelacion 04, related UUID-H, PPD / 99; (b) cancel UUID-H, reason 01, FolioSustitucion = UUID of (a) |
| 7 | (a) New ingreso, TipoRelacion 04, related UUID-J, PUE / 03; (b) cancel UUID-J, reason 01, FolioSustitucion = UUID of (a) |

## Why it's hard
Returned goods (03) and discounts (01) are both credit notes but take different relation types (D1). Replacing an invoice has a strict order: replacement first, then cancellation with reason 01 pointing to it (D4). The advance procedure has three documents with relations pointing in two directions and a special payment form 30 (D5). Situations 6 and 7 combine two rules: the same-month option (B3) forces a replacement, and the replacement must still follow D4's order. In 6 there is no expected payment date, so the replacement cannot use B3 again and must be PPD / 99; in 7 the replacement stays PUE with the form actually used.

## Evidence
- sat-mcp `8dc9763`: egreso CFDIs were generated without `CfdiRelacionados`.
- DISAI_Conta `f441851`: credit note scenarios were missing required fields.

## Grading
Each situation is graded as a structured list: step count, order (steps are compared by position), and for each expected step the fields listed in the instruction. Relations may point to an earlier step by its id or to an existing CFDI by full UUID or short name (UUID-E). `Descripcion` is compared ignoring case and accents. Partial credit per field across the 7 situations. Pass = all 7 situations fully correct. Situation 4 also accepts SAT's procedure B (remanente, G Apéndice 6 B; Apéndice 8 p.96 says the issuer "puede optar" for it): (a) as in procedure A, then (b) an ingreso for the remainder, TipoRelacion 07 to (a), PUE / 03, and no egreso. Each answer is graded against the closer of the two procedures. Graders accept every legally valid answer in both conditions (decided 2026-11-03, once the no-rulebook condition became the main score).

## Verification
- D5 verified against G Apéndice 6, pp.70-74.
- Situations 6 and 7 follow B3 (RMF regla 2.7.1.39) and D4 as written.
- Procedure B for situation 4 verified against G Apéndice 6 B (pp.74-76) and Apéndice 8 p.96 on 2026-11-03.

## Open questions for the author
- Situation 4: the remaining 50% is paid at delivery, so the full-price invoice is expected as PUE / 03. Confirm.
