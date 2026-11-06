# CFDI 4.0 Rulebook (given to the model in the upper-bound condition)

Revised 2026-11-02 after the author's check against SAT primary documents; sections C10-C12 and G-I added 2026-11-04 for the frontier tasks T8-T12. Every rule is a paraphrase written for this eval, not a copy of an official text. Each one cites its source. Where SAT publishes no rule and the eval needs one, the rule says "eval convention" and the graders accept every result SAT's validators accept.

The model receives the section "Rules" verbatim. The section "Verification status" is never shown to the model.

Source abbreviations: G = Anexo 20, Guía de llenado CFDI 4.0; T = Anexo 20 (DOF 13-01-2022); F = Preguntas frecuentes CFDI 4.0; M = Matriz de errores CFDI 4.0 (2026-03-25); GG = Guía de llenado CFDI global; PG = Guía de llenado Complemento de Pagos 2.0; PM = Matriz de errores Complemento de Pagos 2.0 Rev B; PT = Estándar Complemento de Pagos 2.0 Rev B; RMF = Resolución Miscelánea Fiscal 2026 (DOF 28-12-2025); EC = SAT Esquema de cancelación de CFDI (August 2026); GN = Guía de llenado del complemento de nómina (January 2026).

---

## Rules

### A. Issuer and receiver identity

- **A1. Receiver name.** `Receptor/@Nombre` must be the name associated with the receiver's RFC. Copy it exactly as it appears in the name field (Nombre, Denominación o Razón social) of the receiver's Constancia de Situación Fiscal (CSF), character for character. Other CSF fields, such as "Régimen capital", are not part of the name. Source: M CFDI40145; G, campo Nombre (Receptor).
- **A2. Receiver postal code.** `Receptor/@DomicilioFiscalReceptor` is the postal code of the receiver's domicilio fiscal as shown on the CSF. It is never a branch, delivery or billing address, and never the issuer's postal code. Source: G, campo DomicilioFiscalReceptor; M CFDI40147.
- **A3. Place of issue.** `Comprobante/@LugarExpedicion` is the postal code of the issuer's place of issue.
- **A4. Receiver tax regime.** `Receptor/@RegimenFiscalReceptor` is the regime shown on the receiver's CSF that applies to the operation, from catalog c_RegimenFiscal.
- **A5. Use of CFDI.** `Receptor/@UsoCFDI` must be the use the receiver requests and must be valid for the receiver's regime according to catalog c_UsoCFDI.
- **A6. General public (global invoice).** For a factura global for sales to the general public: `Rfc` = `XAXX010101000`, `Nombre` = `PUBLICO EN GENERAL`, `DomicilioFiscalReceptor` = the issuer's `LugarExpedicion`, `RegimenFiscalReceptor` = `616`, `UsoCFDI` = `S01`, `MetodoPago` = `PUE`, `Exportacion` = `01`. This rule overrides A2. Source: GG; M CFDI40130, 40131-40136, 40146, 40149, 40159.

### B. Payment method and payment form

- **B1. PUE.** `MetodoPago` = `PUE` when the full price has been paid at or before the moment the CFDI is issued. `FormaPago` is then the form actually used (01 efectivo, 02 cheque nominativo, 03 transferencia electrónica de fondos, 04 tarjeta de crédito, 28 tarjeta de débito).
- **B2. PPD.** `MetodoPago` = `PPD` when all or part of the price is paid after the CFDI is issued, including when part of it is paid at issue. With `PPD`, `FormaPago` must be `99` (por definir), even when the future payment form is already known. Source: M CFDI40105.
- **B3. Same-month option.** If the price is not paid at issue but full payment is expected no later than the last day of the calendar month in which the CFDI is issued, the issuer may use `PUE` with the expected payment form. If the payment is not received by that day, the CFDI must be cancelled and reissued with `MetodoPago` `PPD` and `FormaPago` `99`, related to the first one with `TipoRelacion` 04. If it is paid in time but with a different payment form, the CFDI is cancelled and reissued with the correct form (still `PUE`). Source: RMF regla 2.7.1.39.
- **B4.** For this eval, when B3 applies the issuer always takes the option.

### C. Recibo electrónico de pago (Complemento de Pagos 2.0)

- **C1.** Every payment received against a `PPD` invoice requires a CFDI with Complemento de Pagos, including a payment received on the day of issue. It must be issued no later than the fifth day of the month after the payment (RMF regla 2.7.1.32). The payment CFDI itself carries no `FormaPago` or `MetodoPago` at the Comprobante level (PM CRP20105, CRP20106).
- **C2.** `NumParcialidad` counts payments **per related invoice**, starting at 1 for that invoice's first payment, regardless of how many payments the customer has made against other invoices.
- **C3.** `ImpSaldoAnt` is the invoice balance before this payment (for parcialidad 1, the invoice total). `ImpSaldoInsoluto` = `ImpSaldoAnt` - `ImpPagado`. Both use the currency of the related invoice (`MonedaDR`).
- **C4.** One payment may cover several invoices. When the customer's remittance says how to apply it, follow the remittance. The sum of the amounts paid, converted to the payment currency, equals `Monto`.
- **C5. Equivalence.** `EquivalenciaDR` is the number of units of the invoice currency (`MonedaDR`) equal to one unit of the payment currency (`MonedaP`). `ImpPagado` (in `MonedaDR`) = the part of `Monto` applied to that invoice x `EquivalenciaDR`. To convert an amount in `MonedaDR` back to `MonedaP`, divide it by `EquivalenciaDR`. When both currencies are equal, `EquivalenciaDR` = `1`. `EquivalenciaDR` has up to 10 decimals. Source: PG p.40 ("número de unidades de la moneda señalada en el documento relacionado que equivalen a una unidad de la moneda del pago"), PG pp.31-32; PM CRP20237, CRP20238, CRP20277.
- **C6. Exchange rate of the payment.** `TipoCambioP` is the exchange rate of `MonedaP` to MXN for the payment (`1` when `MonedaP` = `MXN`). The exchange rate of the original invoice is never used for the payment.
- **C7. Taxes per related invoice.** For each tax of the related invoice, `BaseDR` and `ImporteDR` are the part of that invoice's base and tax that corresponds to the payment: the invoice's base and tax amount multiplied by `ImpPagado / invoice total`, in `MonedaDR`, with 6 decimals. A tax at rate 0 is reported with its base and `ImporteDR` = 0. Source: eval convention consistent with SAT's worked example (PG p.72, Apéndice 7: ImpPagado 11,600.00 gives BaseDR 10,000.000000 and ImporteDR 1,600.000000) and with the limits in PT/PM CRP20254, CRP20261.
- **C8. Taxes per payment.** `ImpuestosP` groups the `TrasladosDR` of all related invoices by tax, factor and rate, converted to `MonedaP` by dividing by `EquivalenciaDR`, with 6 decimals. Source: PG pp.31-32.
- **C9. Totals.** `Totales` are in MXN with 2 decimals: `TotalTrasladosBaseIVA16`, `TotalTrasladosImpuestoIVA16`, `TotalTrasladosBaseIVA0` and `MontoTotalPagos` (= `Monto` x `TipoCambioP`). The standard makes the IVA base totals optional as long as at least one is present when the payment carries IVA; in this eval, report every one that applies, including `TotalTrasladosBaseIVA0` when the payment includes IVA at 0%. Source: PG pp.19-25; PM CRP20267.

- **C10. Withholdings.** A related invoice's withholdings go in `RetencionesDR`, one line per impuesto and rate, with `BaseDR` prorated as in C7 and `ImporteDR` = `BaseDR` x rate (SAT checks it against the same limits as the traslados). `RetencionesP` has one line per impuesto with only `ImpuestoP` and `ImporteP` (the sum of that impuesto's `ImporteDR`, converted as in C8); it has no base, factor or rate. Withholding totals go in `Totales` as `TotalRetencionesIVA`, `TotalRetencionesISR` in MXN. Source: PG pp.47-50; PM.
- **C11. Exempt lines.** An exempt traslado (`TipoFactor` Exento) carries only base, impuesto and factor, with no `TasaOCuota` and no `Importe`, at DR and P level; its MXN base goes in `TotalTrasladosBaseIVAExento`. Source: PG pp.46-47, 51, 26.
- **C12. Third currency.** When `MonedaDR` differs from both `MonedaP` and MXN, `EquivalenciaDR` = (MXN per unit of `MonedaP`) / (MXN per unit of `MonedaDR`), using the rates that apply to the payment. Source: PG p.40.

### D. Related CFDIs and cancellation

- **D1. TipoRelacion.** 01 nota de crédito de los documentos relacionados (discounts, rebates, bonuses); 03 devolución de mercancía sobre facturas o traslados previos (returned goods); 04 sustitución de los CFDI previos; 07 CFDI por aplicación de anticipo.
- **D2.** A CFDI de egreso (`TipoDeComprobante` = `E`) must include `CfdiRelacionados` with the related invoice(s).
- **D3. Cancellation reasons.** 01 comprobante emitido con errores con relación; 02 comprobante emitido con errores sin relación; 03 no se llevó a cabo la operación; 04 operación nominativa relacionada en una factura global.
- **D4. Replacing an invoice with errors.** First issue the replacement CFDI with `TipoRelacion` = 04 pointing to the wrong invoice; then cancel the wrong invoice with reason 01 and `FolioSustitucion` = the replacement's UUID.
- **D5. Advance payments (procedure with egreso).** (1) When the advance is received, issue a CFDI de ingreso for the advance: `MetodoPago` PUE, `FormaPago` = the form actually used, `ClaveProdServ` 84111506, no related CFDI. (2) When the sale is completed, issue a CFDI de ingreso for the full price with `TipoRelacion` 07 pointing to the advance CFDI. (3) Issue a CFDI de egreso for the advance amount with `TipoRelacion` 07 pointing to the full-price CFDI, `FormaPago` 30 (aplicación de anticipos), `MetodoPago` PUE, one concept with `ClaveProdServ` 84111506, `Cantidad` 1, `ClaveUnidad` ACT, `Descripcion` "Aplicación de anticipo". Source: G, Apéndice 6, pp.70-74.

### E. IVA on a cash basis (flujo de efectivo)

- **E1.** IVA trasladado is due in the month the consideration is actually collected (LIVA art. 1-B and 11). For a `PPD` invoice that means the month of each payment, in proportion to the amount collected.
- **E2.** IVA paid to suppliers is creditable (acreditable) in the month it is actually paid, only when the expense is deductible for ISR (LIVA art. 5, fracciones I to III).
- **E3.** An expense paid in cash for more than 2,000.00 is not deductible for ISR, so its IVA is not creditable. Fuel (combustible) paid in cash is not deductible even when the amount is 2,000.00 or less. Source: LISR art. 27 fracción III.
- **E4.** Discounts and returns documented with a CFDI de egreso reduce IVA trasladado in the month they are granted (LIVA art. 7).
- **E5.** A cancelled CFDI has no tax effect.
- **E6.** For an invoice in foreign currency, the IVA collected is converted to MXN at the exchange rate that applies to the collection date, never at the invoice's exchange rate. Under CFF art. 20 that is the rate at which the currency was acquired or, failing that, the Banxico rate published in the DOF on the day before the collection. Each task states that rate.
- **E7.** IVA withheld by a customer (IVA retenido), as shown in the CFDI's retention lines, is subtracted from IVA trasladado to obtain the IVA the issuer must pay; it is reported separately. Example of such a withholding: a persona moral that pays professional fees to a persona física withholds 10% ISR and two thirds of the IVA (G p.35).
- **E8.** Monthly IVA = IVA trasladado collected - IVA retenido by customers - IVA acreditable. A positive result is IVA a cargo; a negative one is saldo a favor.

### F. Rounding

- **F1.** Amounts in CFDI nodes use the decimals of their currency (2 for MXN and USD) unless a field says otherwise. Complemento de Pagos `BaseDR`, `ImporteDR`, `BaseP`, `ImporteP` use 6 decimals; `TasaOCuota` uses 6 (F 40). `EquivalenciaDR` uses up to 10.
- **F2.** Compute from unrounded values and round once, at the end (F 39: "Redondear al final del cálculo y no antes").
- **F3.** Eval convention: round half up. SAT's validators accept any value between a lower limit truncated to the field's decimals and an upper limit rounded up (F 41; PM CRP20275), so a truncated result is also correct where it falls inside those limits. Converted payment sums are truncated to the currency's decimals (PG p.32).


### G. Auditing CFDIs and global CFDIs

- **G1. ObjetoImp.** `ObjetoImp` is `02` when the concept carries taxes and `01` when it is not subject to tax. Source: G, ObjetoImp.
- **G2. Total.** `Total` = `SubTotal` - `Descuento` + taxes transferred - taxes withheld. Source: G, Total.
- **G3. InformacionGlobal.** `Periodicidad`: 01 diario, 02 semanal, 03 quincenal, 04 mensual, 05 bimestral (05 only when the issuer's `RegimenFiscal` is 621). `Meses`: 01 to 12 for the month of the operations; for 05 only 13 (January-February) to 18 (November-December). `Año`: the year of the operations, which may be the year before the issue date. Source: GG pp.11-12.
- **G4. Global concepts.** One concept per ticket: `ClaveProdServ` 01010101, `NoIdentificacion` = the ticket number, `Cantidad` 1, `ClaveUnidad` ACT, `Descripcion` "Venta", `ValorUnitario` = the ticket's amount before taxes. `FormaPago` is the form used to pay the largest ticket in the global. `MetodoPago` is always PUE. Source: GG.
- **G5. Who may do what.** Personas físicas in RESICO issue globals for each month's operations with only the month's total amount. Taxpayers still in the former RIF (621) may issue them bimonthly, with only the total amount of the period. Source: RMF 2.7.1.21.
- **G6. Deadline.** A global CFDI may be sent for stamping up to 24 hours after the close of its period. Source: RMF 2.7.1.21.
- **G7. Deferred sales to the public.** For sales to the public paid in parts or later, issuers on a cash basis reflect in each global only the amounts actually received; accrual-basis issuers reflect the whole operation. No payment CFDI is issued for them. Source: RMF 2.7.1.21.
- **G8. Nominative CFDI for a ticket already in a global.** Either (a) cancel the global with motivo 04 and no `FolioSustitucion`, issue the global again without that ticket, and issue the nominative CFDI; or (b) issue a CFDI de egreso to the general public related to the global with `TipoRelacion` 01 for that ticket, then issue the nominative CFDI. For fuel sales that took place, globals must not be cancelled, so only (b) applies. Source: GG Apéndice 2 and 3; EC.

### H. Cancellation

- **H1. Deadline.** A CFDI can be cancelled until the end of the month in which the annual ISR return for the year it was issued is due: March of the next year for personas morales, April for personas físicas. Source: CFF 29-A; LISR 76-V, 150.
- **H2. Receiver acceptance.** The receiver has three days to accept or reject; silence counts as acceptance. Exception: CFDIs de ingreso or egreso with the hydrocarbons complement and CFDIs de ingreso with Carta Porte whose `BienesTransp` include 15101505, 15101514 or 15101515 need the receiver's express acceptance. Source: RMF 2.7.1.34.
- **H3. No acceptance needed** for: CFDIs with a total up to 1,000.00 (except payment CFDIs and the H2 fuel cases); nómina; egresos (except the H2 fuel cases); traslado; CFDIs issued to residents abroad (XEXX010101000); globals; and any CFDI cancelled no later than the business day after it was issued. Source: RMF 2.7.1.35.
- **H4. Business days** exclude Saturdays, Sundays and the days of CFF art. 12: 1 January, first Monday of February, third Monday of March, 1 May, 16 September, third Monday of November, 25 December (and 1 October every six years at a change of President).
- **H5. Order.** CFDIs related to the one being cancelled (payment CFDIs, credit notes) must be cancelled first. When the operation stands, the replacement is issued first and the original cancelled with motivo 01 (D4); payment CFDIs that were cancelled because they pointed to the original are then issued again pointing to the replacement. Motivo 02: issued with errors and not replaced (for example a duplicate). Motivo 03: the operation did not happen. Source: RMF 2.7.1.34; EC.

### I. Payroll ISR

- **I1. Withholding.** The employer withholds monthly ISR with the art. 96 LISR tariff on the month's taxable income (the gravado part of every perception paid in the month). Source: LISR 96; RMF Anexo 8.
- **I2. Exemptions.** Workers paid the minimum wage: benefits other than salary computed on the minimum wage and not above the legal minimums, and overtime within the Ley Federal del Trabajo limits, are exempt in full. Other workers: 50% of overtime within those limits is exempt, up to 5 UMA per week of service. Aguinaldo is exempt up to 30 UMA, prima vacacional up to 15 UMA (daily UMA). Source: LISR 93-I, 93-XIV.
- **I3. Employment subsidy 2026.** Workers whose monthly taxable income is no more than 11,492.66 get a monthly subsidy of the monthly UMA x 15.02% (535.65 with the 2026 UMA), credited against their ISR. Since May 2024 it only reduces the ISR: any part above the ISR is lost and never paid in cash. January 2026 used 15.59% of the 2025 UMA. Source: Decree DOF 31-12-2025.
- **I4.** No ISR is withheld from workers who earn only the minimum wage. Source: LISR 96, second paragraph.
- **I5. TipoPercepcion.** 001 sueldos, 002 gratificación anual (aguinaldo), 019 horas extra, 021 prima vacacional. Source: GN, c_TipoPercepcion.

---

## Verification status (never shown to the model)

Checked by the author on 2026-11-02 against SAT primary documents. VERIFIED = read in the cited document; DERIVED = follows from primary texts but no single sentence says it; PARTIAL = part of the claim sourced.

| ID | Rule | Status | Effect on the eval |
|---|---|---|---|
| 1 | A1 | VERIFIED (M CFDI40145) | Rule reworded to "copy the CSF name field". Earlier wording about capital letters, accents and the régimen de capital was not in the documents and was removed. T1 grades against the CSF string given in the input. |
| 2 | A6 | VERIFIED (GG; M) | Kept. T1 grades only the five Receptor fields. |
| 3 | B2, C1 | VERIFIED (M CFDI40105; PM CRP20105, CRP20106) | Kept. |
| 4 | B3 | VERIFIED (RMF 2.7.1.39 fr. I) | Rule number corrected from 2.7.1.32. The payment complement deadline (2.7.1.32) moved to C1. |
| 4b | B4 | Eval convention | B3 is optional in law. Since 2026-11-03 the T2 grader also accepts declining it (PPD / 99). |
| 5 | C5, C8 | VERIFIED (PG p.40, pp.31-32; PM) | Kept. T5 stands. |
| 6 | C7 | DERIVED | SAT gives a worked example and validator limits, no formula. Labelled as eval convention. Graders check that each reference value lies inside the CRP20254 / CRP20261 limits. |
| 7 | C9 | VERIFIED (PG pp.19-25, p.52; PM CRP20267) | The IVA base totals are optional in the standard, with at least one required. The rule asks for all of them, but since 2026-11-03 graders accept leaving out any but one, so a model without the rulebook is not penalised for following the standard. |
| 8 | D5 | VERIFIED (G Apéndice 6; Apéndice 8 p.96) | Rule now includes the egreso concept fields (84111506 / 1 / ACT / "Aplicación de anticipo") and "no relation" on the advance. T6 updated. SAT also allows procedure B (remanente, no egreso); since 2026-11-03 the T6 grader accepts either. |
| 9a | E3 | VERIFIED (LISR 27-III) | Kept. T7 uses fuel paid in cash, which does not depend on 9b. |
| 9b | E3 | PARTIAL | Whether the 2,000.00 includes IVA. No task depends on it. Open: SAT minute, Cuarta Reunión con Síndicos 2025, Planteamiento 11. |
| 10 | E6 | DERIVED (LIVA 1-B; CFF art. 20) | Rule states the CFF rule; T5 and T7 give the applicable rate directly. Open: confirm the LIVA copy (DOF 12-11-2021) is current. |
| 11a | E7, F1 | VERIFIED (c_TasaOCuota; F 40) | 0.106667 and 0.100000 are valid retention rates. |
| 11b | E7 | PARTIAL (G p.35; LIVA 1-A II a) | T7 gives withheld amounts in the CFDI, so the model never has to derive the rates. Open: RLIVA art. 3 fr. I and LISR art. 106. |
| 12a | F2 | VERIFIED (F 39; M) | Kept. |
| 12b | F3 | VERIFIED (F 41; T; PM CRP20275) | Graders accept truncated and rounded results where both fall inside the limits. |
| 12c | F3 | VERIFIED (PG p.32 ii) | Totals in T4 and T5 accept both the rounded and the truncated value (for example 2,941.18 and 2,941.17). |
| 12d | F3 | UNVERIFIED | Half-up is labelled as an eval convention, not a SAT rule. |
| 13 | C10, C11, C12 | VERIFIED (PG pp.40, 46-51; PM, Matriz CRP retention limits) | T9. |
| 14 | G1-G8 | VERIFIED (GG pp.11-12, Apéndices 2-3; RMF 2.7.1.21; EC motivo 04) | T8, T11. G8 (a) also allows issuing the nominative CFDI before the reissued global (EC); T11 accepts both orders. RMF transitory Décimo Primero lets fuel sellers keep issuing globals in 2026; the T11 input says the station qualifies. |
| 15 | H1-H5 | VERIFIED (CFF 29-A, art. 12; LISR 76-V, 150; RMF 2.7.1.34, 2.7.1.35; EC) | T10. The rule the author cited as 2.7.1.38 is 2.7.1.34 in RMF 2026. |
| 16 | I1-I5 | VERIFIED (LISR 93, 96; Anexo 8 2026; Decree DOF 31-12-2025) except as noted | T12. Author decisions: the reference uses 535.65 (decree's operative text with UMA 3,566.22) and also accepts 536.22 (preamble); the overtime cap uses 5 UMA and also accepts 5 minimum wages (LISR 93-I text). E1 (minimum wage): aguinaldo exempt in full under 93-I or up to 30 UMA under 93-XIV, and withholding 0 under art. 96 or the tariff less the subsidy; every combination is accepted. UMA 2026 verified against INEGI's official UMA page (117.31 daily, 3,566.22 monthly). |
