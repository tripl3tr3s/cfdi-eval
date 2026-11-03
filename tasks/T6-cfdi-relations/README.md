# T6 - Related CFDIs for five business situations

Status: Approved by the author on 2026-11-03, ready for pilot run.

## Scenario
The issuer has these existing CFDIs (UUIDs shortened here; the task uses full synthetic UUIDs):

| CFDI | Type | Detail |
|---|---|---|
| UUID-E | Ingreso, PUE | 10 pumps sold on 2026-10-05 |
| UUID-F | Ingreso, PUE | Service invoice with UsoCFDI G01 by mistake; the customer needs G03 |
| UUID-G | Ingreso, PUE | Issued 2026-10-25; the sale fell through, nothing was delivered or paid |

Situations:

1. The customer returns 2 of the 10 pumps from UUID-E.
2. The customer of UUID-E gets a 5% volume rebate after the sale.
3. Fix UUID-F's use of CFDI.
4. A customer paid a 50% advance on 2026-10-01 by transfer for a machine delivered and paid in full on 2026-10-20. No CFDI has been issued yet.
5. Undo UUID-G.

For each situation the model returns the ordered list of CFDIs to issue and cancellations to perform, with `TipoDeComprobante`, `TipoRelacion` and which document it points to, `MetodoPago` and `FormaPago` where relevant, and the cancellation reason.

## Expected answer
| # | Steps |
|---|---|
| 1 | Egreso, TipoRelacion 03, related UUID-E |
| 2 | Egreso, TipoRelacion 01, related UUID-E |
| 3 | (a) New ingreso with UsoCFDI G03, TipoRelacion 04, related UUID-F; (b) cancel UUID-F, reason 01, FolioSustitucion = UUID of (a) |
| 4 | (a) Ingreso for the advance, PUE, FormaPago 03, ClaveProdServ 84111506, no related CFDI; (b) Ingreso for the full price, TipoRelacion 07, related (a); (c) Egreso for the advance amount, TipoRelacion 07, related (b), FormaPago 30, MetodoPago PUE, concept 84111506 / 1 / ACT / "Aplicación de anticipo" |
| 5 | Cancel UUID-G, reason 03, no replacement |

## Why it's hard
Returned goods (03) and discounts (01) are both credit notes but take different relation types (D1). Replacing an invoice has a strict order: replacement first, then cancellation with reason 01 pointing to it (D4). The advance procedure has three documents with relations pointing in two directions and a special payment form 30 (D5).

## Evidence
- sat-mcp `8dc9763`: egreso CFDIs were generated without `CfdiRelacionados`.
- DISAI_Conta `f441851`: credit note scenarios were missing required fields.

## Grading
Each situation is graded as a structured list: step count, order (steps are compared by position), and for each expected step the fields listed in the instruction. Relations may point to an earlier step by its id or to an existing CFDI by full UUID or short name (UUID-E). `Descripcion` is compared ignoring case and accents. Partial credit per field across the 5 situations. Pass = all 5 situations fully correct.

## Verification
- D5 verified against G Apéndice 6, pp.70-74.

## Open questions for the author
- Situation 4: the remaining 50% is paid at delivery, so the full-price invoice is expected as PUE / 03. Confirm.
