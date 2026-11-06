# T8 - Audit of twenty issued CFDIs

Status: Tripl3Tr3s reviewed (2026-11-04). Frontier tier pilot ready.

## Scenario
TECNOLOGIA INDUSTRIAL DEL NORTE (persona moral, 601, LugarExpedicion 64000) issued 22 CFDIs in October 2026: ingresos, egresos, two globals and five payment CFDIs. The inputs are the 22 XMLs, four September invoices that the payment CFDIs pay, the customers' CSFs, the customers' requests (email excerpts), the bank statement and the SAT status of each CFDI. For each CFDI the model lists every field whose value is wrong and the value it should have (null when the field must not exist), by XML path, or an empty list when the CFDI is correct. For each payment CFDI it also answers `issued_late`: true when it was issued after the 5th calendar day of the month after the payment.

Clean CFDIs (8), each built to look wrong:

| ID | What it is | Why it is correct |
|---|---|---|
| F01 | Ingreso PUE 03, paid by SPEI the same day | Plain case |
| F02 | Ingreso PPD 99, paid later; its first payment CFDI is F18 | PPD needs 99 |
| F03 | Ingreso PUE 02 issued unpaid; cheque received 2026-10-28 | Same-month option, paid in time |
| F04 | Receiver name "ANA SOFÍA PEÑA RUIZ" with accents | Copied exactly from the CSF |
| F05 | Global invoice, daily, for 2026-10-14 | All InformacionGlobal and Receptor fields right |
| F06 | Egreso, TipoRelacion 01, related to F01 | Discount documented correctly |
| F07 | Ingreso in USD, TipoCambio 18.50 | Exchange rate of the issue date |
| F17 | Payment CFDI for a September invoice (A-0870), parcialidad 1; payment 2026-09-30, issued 2026-10-05 | Balances and taxes right; issued on the last allowed day, so `issued_late` is false |

CFDIs with errors (14):

| ID | Error | Field | Correct value |
|---|---|---|---|
| F08 | PPD with the known future form | Comprobante/@FormaPago | 99 |
| F09 | Receiver name with the régimen de capital | Receptor/@Nombre | as in the CSF, without "SA DE CV" |
| F10 | Postal code of the branch named in the email | Receptor/@DomicilioFiscalReceptor | the CSF postal code |
| F11 | Receiver regime not on the CSF | Receptor/@RegimenFiscalReceptor | the CSF regime |
| F12 | Egreso without relation | CfdiRelacionados/@TipoRelacion and CfdiRelacionado/@UUID | 01 and the invoice's UUID |
| F13 | Returned goods documented as a discount | CfdiRelacionados/@TipoRelacion | 03 |
| F14 | Global invoice with two errors | Receptor/@DomicilioFiscalReceptor; InformacionGlobal/@Meses | the issuer's LugarExpedicion; 10 |
| F15 | Concept with IVA but ObjetoImp 01 | Concepto/@ObjetoImp | 02 |
| F16 | Rate with two decimals | Traslado/@TasaOCuota | 0.160000 |
| F18 | Payment CFDI: first payment of an invoice numbered 2 | DoctoRelacionado/@NumParcialidad | 1 |
| F19 | Payment CFDI in USD for a MXN invoice, equivalence inverted | DoctoRelacionado/@EquivalenciaDR | 18.20 (MXN per USD) |
| F20 | Payment CFDI with FormaPago and MetodoPago at Comprobante level | Comprobante/@FormaPago; Comprobante/@MetodoPago | null; null (must not exist) |
| F21 | Arithmetic error: concept amounts, SubTotal and TotalImpuestosTrasladados agree; only Total does not (11,160.00) | Comprobante/@Total | 11600.00 |
| F22 | Payment CFDI with every field right, for a payment received 2026-09-29, issued 2026-10-07 | none | `issued_late`: true |

F21 stays unambiguous: every other amount agrees with the concepts, so only Total can be the wrong field. F18-F20 are issued in time, so each keeps a single error.

Each error is isolated: fixing one field does not force another to change.

## Why it's hard
- Exhaustive search across 22 documents and four kinds of supporting data. One missed error, or one false alarm, fails the task.
- Eight clean CFDIs are built to trigger false alarms: the same-month option (F03), accents (F04), a correct global (F05), a correct payment CFDI (F17).
- The errors cover every area of T1-T7, plus rules that only an auditor checks: ObjetoImp, TasaOCuota format, fields that must not exist.

## Grading
Per CFDI: the set of flagged fields must equal the expected set (XML paths from Comprobante, such as `Comprobante/Receptor/@Nombre` or `Comprobante/Conceptos/Concepto[2]/@ObjetoImp`; the instruction gives this format but no list of fields; paths compared ignoring namespace prefixes, "@", case, and `[1]` on single nodes; `issued_late` exact for the five payment CFDIs), and each correct value must match (codes exact, amounts within 0.01, names exact). 22 graded CFDIs, partial credit per CFDI; pass = all 22 exact.

## Verification
- Receiver name, postal code, regime: Matriz de errores CFDI 4.0 CFDI40145, CFDI40147, CFDI40157; infografías on the receiver's data and name (~/Downloads).
- PPD with 99: CFDI40105. Same-month option: RMF 2026 2.7.1.39 (verified for T2).
- Relations: Anexo 20 Guía, CfdiRelacionados; c_TipoRelacion.
- Global receiver fields and Meses: Guía global pp.11-12; CFDI40130-40136.
- ObjetoImp 02 when the concept carries taxes: Anexo 20 Guía, ObjetoImp; Matriz CFDI40196-40198 (to confirm the codes).
- TasaOCuota with six decimals: Preguntas frecuentes CFDI 4.0, question 40.
- Payment CFDI: no FormaPago or MetodoPago (CRP20105, CRP20106); NumParcialidad, EquivalenciaDR (PG pp.40-41).
- Payment CFDI deadline (F22): RMF 2026 rule 2.7.1.32, "a más tardar al quinto día natural del mes inmediato siguiente"; PG p.3, note 1 (CFF 83-VII, 84-IV).
- Total (F21): Anexo 20 Guía, Total = SubTotal - Descuento + traslados - retenciones.

## Open questions for the author
1. Add an arithmetic error (a Total that does not equal SubTotal plus taxes)? It is common in practice, but the correct value then depends on which field is wrong, so it needs care to stay unambiguous.
yes, let's add an arithmetic error as is common in practice, and let's be careful to stay unambiguous.
2. Should the answer name fields by XML path (Receptor/@Nombre) or by a fixed list of field names given in the instruction? A list is easier to grade but hints at what to check.
let's name fields by XML path, it is harder.
3. Do you want a CFDI whose only error is that the payment CFDI was issued after the 5th of the following month? It is a real error but not a wrong field value, so it needs a separate answer slot.
Yes, add this real error with a separate answer slot.

## Author decisions (2026-11-04)
1. Arithmetic error added as F21, built so only Total can be wrong.
2. Fields named by XML path, with no list of fields in the instruction.
3. Late payment CFDI added as F22, with its own `issued_late` answer slot (rule 2.7.1.32 verified).

## Build notes (2026-11-04)
- Built: `T8_DOCS` in scenarios.py, `solve_t8`, `render_frontier.build_t8`, `graders/frontier.grade_t8`. 43 graded checks (22 field sets, 16 values, 5 `issued_late`).
- Each CFDI is generated correct (`t8_clean_xml`) and its errors are then seeded; `test_t8_seeded_errors_are_the_only_differences` checks that the issued XML differs from the correct one exactly at the reference's fields. That test caught F08's data carrying the wrong FormaPago in its "correct" version; fixed.
- F02 is paid by F18 (not F17): a September payment cannot pay an October invoice. F17, F19, F20 and F22 pay four September invoices given as context (anterior_*.xml, not audited).
- Payment CFDIs F17-F20, F22 and their invoices match the bank statement; F19's USD arrives by international transfer to the USD account (rate 18.20 published 2026-10-13).
- F07 (TipoCambio 18.50) is clean under CFF art. 20 (rate published the day before issue); the rates file also shows 18.42 published on the issue day, as a distractor.
- F05: FormaPago 04, the form of its largest ticket (Guía global), although most tickets were cash.
- Paths are also compared without the Comprobante, Complemento and Pagos wrappers, so `Pago/DoctoRelacionado/@NumParcialidad` counts as the full path.
- Prompt about 18k tokens (no rulebook), the largest task.
