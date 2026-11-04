# T9 - One USD payment over invoices in MXN, USD and EUR, with withholdings

Status: Reviewed by Tripl3Tr3s (2026-11-04). Frontier tier ready.

## Scenario
Issuer: a persona física (RegimenFiscal 612), an occupational-health physician, who invoices a persona moral, so the customer withholds 2/3 of the IVA on taxed services and 10% ISR on fees (LISR 106). Three PPD invoices (Serie H), all to the same customer:

| Invoice | Currency | Lines | Withholdings (in the invoice) | Total | Paid before |
|---|---|---|---|---|---|
| A, H-0210 (2026-08-03) | MXN | Occupational-health consulting 50,000.00 at IVA 16% | IVA 0.106667: 5,333.35; ISR 0.10: 5,000.00 | 47,666.65 | 15,000.00 on 2026-08-20 and 15,000.00 on 2026-09-18 (payment CFDIs HP-0011 and HP-0019 in the inputs) |
| B, H-0233 (2026-09-10) | USD (TipoCambio 18.40) | Pre-employment medical exams for 10 employees, 2,000.00, IVA exento | ISR 0.10: 200.00 | 1,800.00 | none |
| C, H-0241 (2026-09-20) | EUR (TipoCambio 21.30) | First-aid workshop 3,000.00 at IVA 16%; 20 copies of a first-aid manual the issuer edits, 500.00 at IVA 0% | IVA 0.106667 and ISR 0.10 on the workshop only: 320.00 and 300.00 | 3,360.00 | none |

Each withholding in the invoices is base x rate rounded to cents (5,333.35, not 2/3 of 8,000.00), as SAT's validator requires. The invoices' own exchange rates are distractors.

Payment on 2026-10-14: USD 4,000.00 by transfer (FormaDePagoP 03). Exchange rates published in the DOF the day before: 18.20 MXN per USD, 21.00 MXN per EUR. Remittance note: "Settle invoice H-0210; USD 1,000.00 to invoice H-0233; the rest to invoice H-0241."

The model returns the whole Pago node (MonedaP, TipoCambioP, Monto, every DoctoRelacionado with its taxes and withholdings, ImpuestosP) and the Totales node.

## Expected answer (computed by `solve_t9`; key values)
| DR | MonedaDR | EquivalenciaDR | NumParcialidad | ImpSaldoAnt | ImpPagado | ImpSaldoInsoluto |
|---|---|---|---|---|---|---|
| A | MXN | 18.2 (MXN per USD) | 3 | 17,666.65 | 17,666.65 | 0.00 |
| B | USD | 1 | 1 | 1,800.00 | 1,000.00 | 800.00 |
| C | EUR | 0.8666666667 (EUR per USD, 18.20 / 21.00) | 1 | 3,360.00 | 1,758.73 | 1,601.27 |

C's ImpPagado: the rest of the payment in USD (4,000.00 - 17,666.65 / 18.20 - 1,000.00 = 2,029.304945) times EquivalenciaDR, rounded. SAT's cross-currency limits (PG pp.31-32) also accept 1,758.71 to 1,758.75.

Taxes per DR: each invoice base times ImpPagado / invoice total (6 decimals, in MonedaDR); ImporteDR = BaseDR x rate, the value SAT's validator checks for traslados and retenciones alike:

| DR | Line | BaseDR | ImporteDR |
|---|---|---|---|
| A | Traslado IVA 16% | 18,531.457528 | 2,965.033204 |
| A | Retención IVA 0.106667 | 18,531.457528 | 1,976.694980 |
| A | Retención ISR 0.10 | 18,531.457528 | 1,853.145753 |
| B | Traslado IVA Exento | 1,111.111111 | (none: no TasaOCuota, no Importe) |
| B | Retención ISR 0.10 | 1,111.111111 | 111.111111 |
| C | Traslado IVA 16% | 1,570.294643 | 251.247143 |
| C | Traslado IVA 0% | 261.715774 | 0.000000 |
| C | Retención IVA 0.106667 | 1,570.294643 | 167.498619 |
| C | Retención ISR 0.10 | 1,570.294643 | 157.029464 |

ImpuestosP converts each DR amount to USD (divide by EquivalenciaDR) and groups:
- TrasladosP: one line per impuesto, factor and rate (16%, 0%, Exento): BaseP 2,830.090386 / 301.979739 / 1,111.111111.
- RetencionesP: one line per impuesto only, no base and no rate: IVA 301.877251, ISR 394.120149.

Totales in MXN (each P amount times TipoCambioP 18.20, 2 decimals): TotalRetencionesIVA 5,494.17, TotalRetencionesISR 7,172.99, TotalTrasladosBaseIVA16 51,507.65, TotalTrasladosImpuestoIVA16 8,241.22, TotalTrasladosBaseIVA0 5,496.03, TotalTrasladosImpuestoIVA0 0.00, TotalTrasladosBaseIVAExento 20,222.22, MontoTotalPagos 72,800.00.

## Why it's hard
- EquivalenciaDR runs three ways in one payment: 18.20 for MXN (not 1/18.20), 1 for USD, and a cross rate for EUR built from two MXN rates (0.8666666667, not 1.1538461538).
- Invoice A is at parcialidad 3; its balance comes from two earlier payment CFDIs.
- Withholdings appear at DR level with base and rate, but at P level only per impuesto (RetencionP has ImpuestoP and ImporteP only; one per impuesto).
- The exento line has a base but no rate or amount, and has its own Totales field.
- Withholdings apply to C's workshop line only, not to the book line.
- Totales convert from USD to MXN with TipoCambioP, while the DR amounts stay in each invoice's currency.

## Evidence
- sat-mcp `80030c1` (T4): DR and P tax amounts at the wrong precision, `TotalImpuestosTrasladosP` never summed. T9 extends T4's failure mode to withholdings and cross-currency payments.

## Grading
- Codes and counts exact: MonedaP, MonedaDR, NumParcialidad, ObjetoImpDR (02), TipoFactor, number of DRs, of tax lines per DR, of TrasladosP and RetencionesP lines.
- EquivalenciaDR within 0.0000000001. TipoCambioP numerically exact.
- ImpSaldoAnt, ImpPagado, ImpSaldoInsoluto: within 0.01. C's ImpPagado is also accepted anywhere inside SAT's cross-currency limits (1,758.71 to 1,758.75, PG pp.31-32); the grader then recomputes the expected answer from the model's value and grades against the closer of the two (`best_match`). The limit formula is printed as an image in PG p.32; the code follows its text (each amount plus or minus half a unit, divided by EquivalenciaDR plus or minus half its last decimal, lower truncated, upper rounded up).
- BaseDR within 0.000002; ImporteDR inside SAT's limits for its base (lower truncated, upper rounded up). BaseP and ImporteP within 0.0001 (division by EquivalenciaDR).
- Totales: each given field within 0.01. All but MontoTotalPagos are optional ("se puede registrar", PG pp.20-26), but at least one IVA base total (PG p.49, BaseP) and at least one withholding total (PG p.50) must be present.
- 84 graded checks; pass = all correct.

## Verification
- EquivalenciaDR definition and the EUR/USD example: PG p.40. Cross-currency limits and truncation of the converted sum: PG pp.31-33.
- RetencionesP one line per impuesto, ImporteP the sum of ImporteDR: PG p.50.
- Exento: TasaOCuotaDR and ImporteDR required only for Tasa or Cuota (PG pp.46-47); TrasladoP with only BaseP, ImpuestoP, TipoFactorP for exento (PG p.51); TotalTrasladosBaseIVAExento (PG p.26).
- Totales in MXN via TipoCambioP: PG pp.20-26.
- Withholding rates come from the invoices; the task never asks the model to derive them.
- Retention ImporteDR validated between limits like the traslados: Matriz de errores CRP ("El valor del campo ImporteDR que corresponde a Retención no se encuentra entre el límite inferior y superior permitido").
- Exempt medical services: LIVA 15-XIV, RLIVA 41. ISR withholding on fees paid by a company: LISR 106. Books edited by the seller at 0%: LIVA 2-A I i.

## Open questions for the author
1. (Superseded by the author decision below.) Is a house rented to a company for employee housing still IVA exento (LIVA 20-II) when the tenant is a persona moral? If not, change B to another exempt service.
Si eres persona física y le rentas un inmueble a una empresa (persona moral), esa empresa está obligada a retenerte el 10% de ISR sobre el monto de la renta (art. 116 LISR) y dos terceras partes del IVA que le trasladas (art. 1-A LIVA y su reglamento)
Retiene la persona moral (la empresa) que te paga la renta. Cuando una persona física le renta un inmueble a una persona moral, esta debe retenerte el 10% de ISR sobre el monto de la renta como pago provisional (art. 116, último párrafo, LISR) y dos terceras partes del IVA que le trasladas (art. 1-A, fr. II, inciso a, LIVA, y su reglamento). La empresa entera esas retenciones al SAT a tu nombre y tú las acreditas: no son un impuesto extra, sino anticipos. Si rentas a otra persona física, no hay retención.

El arrendamiento de inmuebles por personas físicas tributa en el Capítulo III del Título IV de la LISR (arts. 114 a 118). La obligación de retener solo existe cuando el inquilino es una empresa; entre particulares, tú pagas tus impuestos directamente.

¿Y es obligatorio? Sí, y no se negocia: el artículo 116 de la LISR dice que las personas morales «deberán retener», y el artículo 1-A, fracción II, inciso a), de la LIVA usa la misma fórmula. No hay cláusula de contrato que lo desactive, y la empresa que no retiene responde del impuesto como responsable solidario (art. 26, fr. I, del CFF). Lo que sí cambia el número es el régimen del arrendador: si estás en RESICO, la retención de ISR no es del 10 %, sino del 1.25 %.
2. Books edited by the issuer at IVA 0% (LIVA 2-A I i): confirm, or replace with another 0% item.
confirmed, IVA 0%
3. Should ImpPagado for C accept only 1,758.73, or every value inside SAT's variation limits?
let's do every value inside SAT's variation limits

## Difficulty probe (`results/pilots/probe-T9`, 2026-11-04)
Opus 5.5, GPT-6.1 Sol and Grok 4.7, no rulebook, effort high, 2 tries each: Opus 1/2, Sol 1/2, Grok 2/2. Gate met (a top model fails with a verified model error). Both failures are arithmetic slips late in the answer (Opus: one BaseP conversion; Sol: two Totales multiplications), with every DR value right. No model fell for a knowledge trap, so T9 mainly measures exact computation over many interacting fields. After the probe the answer template stopped naming the tax-node attributes, and RetencionP's shape (no BaseP, TipoFactorP or TasaOCuotaP) became graded.

## Author decisions (2026-11-04)
1. Invoice B is a medical service, not house rent. Rent is billed under regime 606 while A and C are under 612, and a payment CFDI carries one issuer regime (PG p.12), so rent would make the answer ambiguous. Medical services by a physician are IVA exempt (LIVA 15-XIV, RLIVA 41) and fees paid by a company carry 10% ISR withholding (LISR 106), so the traps stay the same. The author's note on rent withholdings (LISR 116, LIVA 1-A II a) was checked and is correct; unfurnished house rent is also exempt (LIVA 20-II), furnished rent is not (RLIVA 45).
2. Books edited by the issuer at IVA 0%: confirmed.
3. ImpPagado for C: every value inside SAT's variation limits is accepted.
