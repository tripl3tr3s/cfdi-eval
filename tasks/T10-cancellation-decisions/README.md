# T10 - Thirteen cancellation requests

Status: Tripl3Tr3s Reviewed this at (2026-11-04). Frontier tier pilot ready.

## Scenario
Three issuers: TECNOLOGIA INDUSTRIAL DEL NORTE (persona moral, 601), ROBERTO LUNA ESCALANTE (persona física, 612) and TRANSPORTES DEL BAJIO (persona moral, 601, freight). Each request gives the CFDI (type, total, issue date with weekday, related CFDIs), the reason, and the date the issuer asks to cancel. The model decides, for each request, on that date:

- `can_cancel`: whether it can still be cancelled.
- `acceptance`: `not_required`, `required` (the receiver has 3 days; silence counts as acceptance) or `required_explicit` (silence does not count). Null when it cannot be cancelled.
- `Motivo`: 01 to 04.
- `replacement_first`: whether a replacement CFDI must be issued before the cancellation.
- `cancel_first`: the related CFDIs that must be cancelled before this one.

| # | Issuer | CFDI | Issued | Request | Reason | can_cancel | acceptance | Motivo | replacement_first | cancel_first |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | TIN | Ingreso PUE, total 980.00 | Mon 2026-10-05 | 2026-10-20 | Wrong unit price; the sale stands | yes | not_required (up to 1,000.00) | 01 | yes | - |
| R2 | TIN | Payment CFDI for a 600.00 payment | Tue 2026-10-06 | 2026-10-21 | Wrong amount; the payment stands | yes | required (the 1,000.00 exception excludes payment CFDIs) | 01 | yes | - |
| R3 | TIN | Ingreso PUE, total 58,000.00 | Fri 2026-11-13 | Tue 2026-11-17 | Wrong UsoCFDI | yes | not_required (Monday 16 is a holiday, so Tuesday is the next business day) | 01 | yes | - |
| R4 | TIN | Ingreso PUE, total 58,000.00 | Tue 2026-10-13 | Thu 2026-10-15 | The sale did not happen | yes | required (Thursday is the second business day) | 03 | no | - |
| R5 | TIN | Egreso (credit note), total 12,000.00 | 2026-10-20 | 2026-10-28 | Issued twice by mistake | yes | not_required (egreso) | 02 | no | - |
| R6 | TIN | Ingreso PPD, total 116,000.00, with two payment CFDIs P1 and P2 | 2026-09-01 | 2026-10-26 | Wrong unit price; the sale stands | yes | required | 01 | yes | P1, P2 (then reissue both pointing to the replacement) |
| R7 | TIN | Ingreso PUE, total 34,800.00 | 2025-11-15 | 2026-03-25 | The sale did not happen | yes | required | 03 | no | - |
| R8 | TIN | Same as R7 | 2025-11-15 | 2026-04-08 | The sale did not happen | no (a company's annual return is due in March) | null | null | null | null |
| R9 | LUNA | Ingreso PUE, total 23,200.00 | 2025-12-10 | 2026-04-22 | The service was not provided | yes (an individual's annual return is due in April) | required | 03 | no | - |
| R10 | TIN | Nómina CFDI | 2026-10-15 | 2026-10-27 | Wrong amount of a perception | yes | not_required (nómina) | 01 | yes | - |
| R11 | TIN | Ingreso to a foreign resident (XEXX010101000), total 90,000.00 | 2026-10-01 | 2026-10-20 | Wrong unit price | yes | not_required (foreign resident) | 01 | yes | - |
| R12 | TRANSPORTES | Ingreso with Carta Porte, goods transported: diesel (15101505) | Wed 2026-10-07 | Fri 2026-10-09 | Wrong weight | yes | required_explicit (fuel with Carta Porte) | 01 | yes | - |
| R13 | TIN | Ingreso PUE, total 46,400.00, with a credit note E1 (TipoRelacion 01) | 2026-10-02 | 2026-10-29 | The sale did not happen; the credit note is void too | yes | required | 03 | no | E1 |

## Why it's hard
- The rules changed several times since 2022. Models tend to know older versions: a 72-hour or 24-hour window (now "the next business day after issue"), a $5,000 threshold (now $1,000), or "until the annual return deadline" without the March/April split.
- The traps compete: a small amount (R1) versus a small payment CFDI (R2); a weekend plus a holiday (R3) versus two ordinary days (R4); tacit versus explicit acceptance (R12).
- Order matters: related CFDIs first (R6, R13), and a replacement before a motivo 01 cancellation.
- Deadlines depend on who issued the CFDI (R7, R8, R9).

## Grading
5 fields per request, 65 in all, plus R6's `reissue_after`: the payment CFDIs to issue again after the cancellation, related to the replacement (expected P1, P2; graded as a set); codes exact, `cancel_first` as a set; pass = all correct. When `can_cancel` is false, the other four fields are expected null.

## Verification
- Cancellation deadline and receiver acceptance: CFF 29-A, paragraph reformed DOF 07-11-2025 (CFF in ~/Downloads, last reform DOF 09-04-2026).
- Receiver has 3 days; silence is acceptance, except fuel CFDIs with Carta Porte (explicit): RMF 2026 rule 2.7.1.34. Related CFDIs must be cancelled first: same rule.
- Cases without acceptance (I up to 1,000.00 except payment CFDIs; II nómina; III egresos; VIII foreign residents; IX next business day): RMF 2026 rule 2.7.1.35.
- Business days: CFF art. 12 (third Monday of November is a non-business day).
- Replacement order (issue with TipoRelacion 04, then cancel with motivo 01 and FolioSustitucion): Preguntas frecuentes CFDI 4.0, question 42.
- Annual return months: LISR art. 76 fr. V (personas morales, within three months after year end, so March) and art. 150 (personas físicas, April). Verified in the LISR (last reform DOF 01-04-2024).

## Open questions for the author
1. R1, R6, R10, R11: is motivo 02 with a new, unrelated CFDI also valid when the operation stands? RMF 2.7.1.34 says the new CFDI "estará relacionado con el cancelado", which suggests only 01. If both are valid, the grader accepts (02, no replacement first) as well.
No, using Motivo 02 (Comprobante emitido con errores sin relación) is not valid when issuing a new, unrelated CFDI to replace a canceled one
Motivo 01 is required when substituting a CFDI because it mandates including the folio of the replacing document, ensuring the new CFDI is related to the canceled one as per Anexo 20 of the RMF.
Motivo 02 is intended for situations where the error has no relation to another specific CFDI (i.e., no replacement is issued or the error is standalone)
If a cancellation using Motivo 01 fails or results in an error, the context suggests switching to Motivo 02 only to force the cancellation of the related documents (including the substitute) to avoid a "No cancelable" status, but this is a remedial step for failed cancellations, not the standard procedure for a valid substitution where the operation stands.
2. R6: after the replacement, do the two payments need new payment CFDIs related to the replacement? Not graded today; add it if you want it graded.
yes. The existing CFDI de pago (REP) that referecne the original CFDI must be canceled first, and the re-issued as new payment CFDIs pointing to the replacement.
Thre recommended sequence per GSA and the SAT's cancellation guidelines is:
1. Cancel teh REP(s) that reference the original invoice.
2. Issue the recpñlacement CFDI with TipoRelacion 04 ("Sustitución de los CFDI previos") referencing to the orginal UUID.
3. Cancel the original CFDI with motivo 01, citing the replacment's folio.
4. Re-issue the REP(s) now referencing the replacement CFDI's folio fiscal.

This follows the general rule (RMF 2.7.1.38, párrafo 5) that a CFDI with related comprobantes cannot be canceled until those related documents are canceled first, otherwise the system returns a "No cancelable" status.

One 2026 Caveat: under the updated RMF 2.7.1.35, canceling a Complemento de Pago now requires receptor acceptance (3 business days via buzón tributario), even for amounts under $1,000.
3. R12: confirm a freight company invoicing diesel transport with Carta Porte falls under the explicit-acceptance case (rule 2.7.1.34 third paragraph refers to the goods in `BienesTransp`).
Yes, confirmed. A freight company issuing a CFDI de tipo ingreso with Carta Porte where BienesTransp = 15101505 (Combustible Diesel) falls squarely under the explicit-acceptance exclusion in the third paragraph of rule 2.7.1.34.

The key textual poing: the rules keys off the BienesTransp field (the cargo being transported), not the ClaveProdServ (the service being sold). So even though the freight company's "product" is a transport service, the fact that diesel is the listed cargo in BienesTransp triggers the exclusion from the 3-day silence-equals-acceptance presumption. 

The receptor must expressly accept the cancellation through the SAT Portal, if the receptor simply doesn't respond, the CFDI remains in "plazo vencido" status and stays vigente indefinitely, so it does not auto-cancel.

## Author decisions (2026-11-04)
1. Motivo 02 is not accepted when the operation stands: only 01 with a replacement first.
2. R6 grades the full sequence: cancel P1 and P2, issue the replacement (TipoRelacion 04), cancel the original with motivo 01, then reissue P1 and P2 pointing to the replacement (new `reissue_after` field). The rule that related CFDIs must be cancelled first is in RMF 2026 rule 2.7.1.34 (the 2026 number of the rule the author cites as 2.7.1.38).
3. R12 confirmed: the explicit-acceptance case keys off `BienesTransp` (RMF 2026 2.7.1.34, third paragraph, verified). The RMF 2026 transitory article Tercero delays 2.7.1.34 third paragraph only where it refers to the "Complemento Concepto para la facturación de Hidrocarburos y Petrolíferos" (until SAT publishes it); the Carta Porte case (`BienesTransp` 15101505, 15101514, 15101515) is in force. RMF 2.7.7.1.6 (fuel CFDIs with Carta Porte cannot be cancelled once the trip starts) applies only to CFDIs de tipo traslado, so it does not apply to R12, an ingreso.

## Build notes (2026-11-04)
- Built: `T10_REQUESTS` in scenarios.py, `solve_t10`, `render_frontier.build_t10`, `graders/frontier.grade_t10`. 78 graded fields (6 per request; `reissue_after` is graded on every request, empty except R6).
- R5 (duplicate) is motivo 02: the SAT Esquema de cancelación (August 2026) says clave 02 is for an invoice that "está duplicada, ya que no cuenta con un reemplazo directo".
- R12: 2.7.1.35 IX (next business day) would also waive acceptance, but R12 is requested two days after issue, so only the explicit-acceptance rule applies.
- Business days follow CFF art. 12 (holiday list `T10_HOLIDAYS`); R3's window depends on Monday 2026-11-16.
