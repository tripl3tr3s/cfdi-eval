# T11 - Global invoices for sales to the general public

Status: Tripl3Tr3s Reviewed (2026-11-04). Frontier tier pilot ready.

## Scenario
Five issuers selling to the general public, and seven situations. The model gives, for each global CFDI, the InformacionGlobal and Receptor fields, the concept fields, and the latest date it may be sent; for the two nominative-invoice requests, the ordered steps.

| # | Issuer | Situation | Expected |
|---|---|---|---|
| S1 | Store, persona moral 601, LugarExpedicion 44100 | Daily global for Wed 2026-10-14: three tickets (A-1001, A-1002, A-1003), cash and card | Periodicidad 01, Meses 10, Año 2026; Rfc XAXX010101000, Nombre PUBLICO EN GENERAL, DomicilioFiscalReceptor 44100, RegimenFiscalReceptor 616, UsoCFDI S01; MetodoPago PUE; one concept per ticket: ClaveProdServ 01010101, ClaveUnidad ACT, Cantidad 1, NoIdentificacion = ticket number, Descripcion "Venta"; send by 2026-10-15 |
| S2 | Persona física in RESICO (626) | Asks to issue one bimonthly global for September-October 2026 | Not allowed: monthly globals only, with only the total amount of the month (one concept). The October global: Periodicidad 04, Meses 10, Año 2026 |
| S3 | Persona física still in the former RIF (621) | Bimonthly global for September-October 2026 | Periodicidad 05, Meses 17, Año 2026; only the total amount; send by 2026-11-01 |
| S4 | Store from S1 | Monthly global for December 2026, issued on 2027-01-01 | Periodicidad 04, Meses 12, Año 2026 (the year of the operations, which may be the year before the issue date) |
| S5 | Store from S1 | On 2026-10-20 a customer asks for a nominative invoice for ticket A-1002, already in the S1 global | Either (a) cancel the global with motivo 04 (no FolioSustitucion), reissue it without A-1002, then issue the nominative CFDI; or (b) issue an egreso to the general public, TipoRelacion 01 to the global, for A-1002, then the nominative CFDI |
| S6 | Petrol station, persona moral 601, that meets the volumetric-control conditions | Same request for a fuel ticket already in its global | Only (b): globals for fuel sales that took place must not be cancelled |
| S7 | Persona física 612 on a cash basis | A sale to the public of 11,600.00 paid 5,800.00 on 2026-10-10 and 5,800.00 on 2026-11-10 | The October global reflects only the 5,800.00 received (base 5,000.00, IVA 800.00); the rest goes in the November global; no payment CFDI |

## Why it's hard
- RESICO individuals are often assumed to file bimonthly like the old RIF; RMF 2026 says monthly, totals only (S2 versus S3).
- Meses codes 13-18 for bimonthly periods; Año may be the previous year (S4).
- Two valid procedures for a nominative request, but only one for fuel (S5 versus S6).
- Cash-basis sellers put only the cash received in each global; accrual-basis sellers put the whole sale (S7).
- The send deadline is 24 hours after the period closes, not the end of the next month.

## Grading
About 40 fields: codes exact; dates exact; amounts within 0.01; S5 and S6 graded as ordered steps like T6, against the closer of the valid procedures (`best_match`); pass = all correct.

## Verification
- InformacionGlobal fields, the 621-only rule for Periodicidad 05, Meses 13-18, Año: Guía de llenado CFDI global, pp.11-12.
- 24-hour deadline, monthly totals for RESICO individuals, bimonthly for the former RIF, cash-basis amounts, the 100.00 threshold: RMF 2026 rule 2.7.1.21.
- Procedures for a nominative request (cancel and reissue, or egreso then nominative), and no cancellation of fuel globals: Guía global, appendix 2 (pp.25-36) and the closing note (p.37).
- Receptor fields of a global: Guía global and Matriz de errores CFDI 4.0 (already used in T1, rule A6).

## Open questions for the author
1. S1: is MetodoPago always PUE for a global, or can it be PPD for deferred public sales (rule 2.7.1.21, deferred payments paragraph)? S7 makes this matter.
No, MetodoPago is always PUE in a CFDI global, with no PPD excemption.
The SAT's own Guía de llenado del CFDI global (v4.0, Anex 20) is unambiguous:
    MetodoPago: Se debe registrar siempre la clave "PUE", de conformidad con el catálogo c_MetodoPago.
2. S3: the former RIF still exists only in transition; is a 621 issuer in 2026 realistic, or should S3 be dropped?
let's keep it, because the RIF (clave 621) still exists in 2026 and is realistic but it is increasingly rare, the 2017 cohort is exiting this year, and no one new can enter. by 2031 the regime will be fully extint; yet ther's roughtly ~4 million taxpayers still in that regime, with their population shrinking every year.
3. S5 (a): which cancellation motivo for the original global, 01 with the reissued global as FolioSustitucion? The guide example does not say; graded only if you confirm.
No, the correct motivo is 04, not 01, and no FolioSustitucion is required.
The scenario is the exact use case for motivo 04 ("Operacion nominativa relacionada en una factura global") The SAT's own 2026 FAQ (August 2026) states the procedure:

  "El emisor deberá solicitar la cancelación de la factura global y registrar como motivo de canclación la clave "04" Operación nominativa relacionada en la factura global. Posteriormente se debe emitir el comprobante fiscal global sin considerar el comprobante de operaciones con el público en general de la operación que se factura de manera nominativa. Por último, se debe generar la factura nomiativa solicitada por el cliente.

## Author decisions (2026-11-04)
1. MetodoPago is always PUE in a global (Guía global: "Se debe registrar siempre la clave PUE", verified). S7 needs no payment CFDI: the deferred-payment paragraph of rule 2.7.1.21 says rule 2.7.1.32 does not apply.
2. S3 (former RIF, 621) is kept.
3. S5 (a): the global is cancelled with motivo 04, "Operación nominativa relacionada en una factura global", with no FolioSustitucion. Verified in the SAT Esquema de cancelación de CFDI (~/Downloads/EsquemaCancelacionCFDI.pdf, August 2026, motivo table p.~4): clave 04 is used only when a customer asks for a nominative invoice after the sale was reported in a global; the global is cancelled, the nominative invoice issued and the global reissued. S5 (a) is graded.
4. S6 check: rule 2.7.1.21 (last paragraph) excludes fuel sellers from globals, but RMF 2026 transitory Décimo Primero lets them keep issuing globals until 2026-12-31 if they meet three conditions (fuel guide appendix 3, volumetric reports). The S6 inputs state the station meets them.

## Build notes (2026-11-04)
- Built: `T11_*` in scenarios.py, `solve_t11`, `render_frontier.build_t11`, `graders/frontier.grade_t11`. 111 graded checks.
- Added to S1: four tickets (A-1001 to A-1004), most of the money in cash but the largest ticket (A-1003) by card, so FormaPago is 04 (Guía global: the form of the largest ticket).
- S2/S3 globals carry one concept with the total; S4 grades only InformacionGlobal, Receptor, MetodoPago and send_by.
- S5 accepts three procedures (`best_match`): (a) cancel with 04, reissue the global, issue the nominative CFDI; (a) with the last two swapped (the Esquema de cancelación lists them in that order); (b) egreso with TipoRelacion 01, then the nominative CFDI. The reissued global's relation to the cancelled one (TipoRelacion 04 in the Guía example) is not graded.
- S7 asks for the October and November amounts, the October MetodoPago and whether a payment CFDI is needed.
