# CFDI 4.0 Rulebook (given to the model in the upper-bound condition)

Revised 2026-11-02 after the author's check against SAT primary documents. Every rule is a paraphrase written for this eval, not a copy of an official text. Each one cites its source. Where SAT publishes no rule and the eval needs one, the rule says "eval convention" and the graders accept every result SAT's validators accept.

The model receives the section "Rules" verbatim. The section "Verification status" is never shown to the model.

Source abbreviations: G = Anexo 20, Guía de llenado CFDI 4.0; T = Anexo 20 (DOF 13-01-2022); F = Preguntas frecuentes CFDI 4.0; M = Matriz de errores CFDI 4.0 (2026-03-25); GG = Guía de llenado CFDI global; PG = Guía de llenado Complemento de Pagos 2.0; PM = Matriz de errores Complemento de Pagos 2.0 Rev B; PT = Estándar Complemento de Pagos 2.0 Rev B; RMF = Resolución Miscelánea Fiscal 2026 (DOF 28-12-2025).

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
