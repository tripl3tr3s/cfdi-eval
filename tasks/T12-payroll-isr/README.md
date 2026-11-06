# T12 - Payroll ISR and the 2026 employment subsidy

Status: Tripl3Tr3s reviewed (2026-11-04). Frontier tier pilot ready. Sources in ~/Downloads.

## Scenario
TECNOLOGIA INDUSTRIAL DEL NORTE pays six employees for December 2026 (monthly payroll). The inputs give each employee's salary and extra items, the 2026 monthly ISR tariff (art. 96), the 2026 UMA and the general minimum wage ($315.04 per day). The model gives, per employee: each perception split into gravado and exento, the ISR under art. 96, the employment subsidy, the ISR withheld, and the CFDI de nómina totals (TotalPercepciones, TotalGravado, TotalExento, TotalImpuestosRetenidos, the subsidy line).

The table matches the built inputs (`input/empleados_diciembre_2026.txt`) and the reference (`reference/T12.json`). Every employee gets an aguinaldo, as the LFT requires in December.

| Employee | Paid in December | Main trap | Reference: ISR by tariff / subsidy / withheld |
|---|---|---|---|
| E1 | Minimum wage: salary 9,451.20, 6 hours of double-time overtime 472.56, aguinaldo 4,725.60 (15 days) | Overtime and the legal-minimum aguinaldo of a minimum-wage worker are exempt in full (LISR 93-I); with only the minimum wage taxable, nothing is withheld | 669.31 / 0.00 / 0.00 (alternatives accepted, see Build notes) |
| E2 | Salary 11,000.00, aguinaldo 5,500.00 | The aguinaldo above 30 UMA is gravado and pushes taxable income (12,980.70) above 11,492.66, so no subsidy | 1,072.91 / 0.00 / 1,072.91 |
| E3 | Part-time: salary 7,200.00, aguinaldo 3,600.00 | ISR (433.16) below the subsidy (535.65): the subsidy is credited only up to the ISR, nothing is paid in cash | 433.16 / 433.16 / 0.00 |
| E4 | Salary 24,000.00, 8 hours of double-time overtime 1,600.00, prima vacacional 2,400.00, aguinaldo 12,000.00 | Overtime 50% exempt up to 5 UMA per week (586.55); prima vacacional exempt up to 15 UMA (1,759.65) | 5,402.78 / 0.00 / 5,402.78 |
| E5 | Salary 60,000.00, aguinaldo 60,000.00 (30 days) | Top tariff brackets; the instruction says the employer does not use RLISR art. 174 | 28,881.69 / 0.00 / 28,881.69 |
| E6 | Salary 9,900.00, aguinaldo 4,950.00 | Taxable 11,330.70, just under the 11,492.66 limit, so the full subsidy applies | 873.80 / 535.65 / 338.15 |

## Why it's hard
- The subsidy decree of DOF 31-12-2025 is new: 15.02% of the monthly UMA (535.65 with the 2026 UMA; the decree's preamble says 536.22, also accepted), income limit $11,492.66, 15.59% of the 2025 UMA for January. Models are likely to use the 2024 or 2025 figures (13.8%, $10,171.00 limit) or the pre-2024 table.
- Since May 2024 the subsidy only reduces ISR; it is not paid in cash when it exceeds the ISR. Models trained on older payroll practice pay the difference.
- Partial exemptions are in UMA, per concept, with different rules for minimum-wage workers.
- The limit is tested against the month's taxable income, including the gravado part of the aguinaldo (E2, and E6 just under it).

## Grading
87 checks, per employee: the number of perception lines; ImporteGravado and ImporteExento per TipoPercepcion (001, 002, 019, 021); TotalGravado, TotalExento, isr_tarifa, subsidio_aplicado, isr_retenido, subsidio_en_efectivo. Amounts within 0.01, keys exact; pass = all correct. Where the law can be read more than one way (subsidy 535.65 or 536.22; overtime cap 5 UMA or 5 minimum wages; E1's aguinaldo exempt in full or up to 30 UMA, and its withholding 0 or the tariff less the subsidy), every reading is accepted and the employee is graded against the closest one (`best_match`). For example, E1 with the aguinaldo exempt up to 30 UMA gives a tariff of 800.55, less 535.65, so 264.90 withheld; failure reports then show 264.90 as the expected value. RLISR art. 174 is excluded by the instruction, so it is not an accepted alternative.

## Verification
- Subsidy: Decreto que modifica el subsidio para el empleo, DOF 31-12-2025 (in ~/Downloads): 15.02%, $536.22, $11,492.66, 15.59% for January, periods shorter than a month (divide by 30.4).
- RLISR (DOF 08-10-2015, last reform DOF 06-05-2016, in ~/Downloads): art. 174, the optional procedure for the aguinaldo and other annual payments ("la persona que haga dichos pagos podrá optar por retener", verified). The older RLISR also in ~/Downloads has the same procedure as art. 142.
- Nómina CFDI fields: Guía de llenado del complemento de nómina 1.2 (~/Downloads, dated 31-12-2021).
- **Missing, needed before building:**
  1. The LISR (arts. 93 I, XIV, XV for the exemptions; 94; 96 for the withholding). (already downloaded) The RLISR is only the regulation.
  2. RMF 2026 Annex 8, with the 2026 monthly tariff of art. 96. (Already in Downloads)
  3. The current nómina guide, or SAT's notice on reporting the employment subsidy since May 2024 (OtroPago 002, SubsidioCausado). The 2021 guide predates the subsidy changes.( the guide is up to date)
- The 2026 UMA value (INEGI, DOF January 2026); the decree implies a monthly UMA of about 3,570.04. (the current monthly value verified against INEGI DOF January 9 2026 is $3,566.22, daily = $117.31)

## Open questions for the author
1. December payroll (aguinaldo traps) or January 2026 payroll (the 15.59% January rule)? Both in one task makes it two payroll periods.
Let's do December payroll, Aguinaldo traps.
2. Should the task include IMSS employee contributions? They do not affect ISR here, so they are left out to keep the task focused.
let's keep the task focused and do not add the IMSS employee contributions.
3. E1: confirm the minimum-wage overtime exemption (LISR 93 I) applies to the general minimum wage zone used here.
Yes, the exemption keys off "el salario mínimo general para una o varias áreas geográficas," so a worker earning $440.87 in the ZLFN gets the same 100% overtime exemption as one earning $315.04 in the general zone. The relevant figure is always the minimum-wage of the worker's own geographic area.
So, for a worker earning above minimum, only 50% of double-time overtime is exempt, capped at $586.55/week. The 50% cap for above minimum workers is 5 UMA =$586.55/week.

## Author decisions and source checks (2026-11-04)
1. December payroll, with the aguinaldo traps.
2. No IMSS employee contributions.
3. E1 confirmed: minimum-wage workers' overtime is fully exempt within the LFT limits (LISR 93-I, verified).
4. Sources now in ~/Downloads: LISR (last reform DOF 01-04-2024; arts. 93, 94, 96), RMF 2026 Annex 8 (2026 monthly tariff), Guía de llenado de nómina (January 2026 edition, cash-subsidy appendix 5 repealed).
5. UMA 2026 (INEGI, DOF 09-01-2026, in force from 2026-02-01): 117.31 daily, 3,566.22 monthly. The decree's operative text says the subsidy is the monthly UMA times 15.02%, which gives **535.65**; the decree's preamble says $536.22, apparently from an estimated UMA. Author decision: the reference uses 535.65 and the grader also accepts 536.22.
6. Overtime cap for workers above the minimum wage: the LISR 93-I text says five times the minimum wage of the worker's area per week (5 x 315.04 = 1,575.20); the author and common payroll practice use 5 UMA (5 x 117.31 = 586.55) after the 2016 de-indexation. Author decision: the reference uses 5 UMA and the grader also accepts 5 minimum wages (`best_match`).
7. UMA 2026 verified (2026-11-05) against INEGI's official UMA page (saved in ~/Downloads as UMA.html): 117.31 daily, 3,566.22 monthly, 42,794.64 yearly. The page gives the values, not the DOF publication date.

## Build notes (2026-11-04)
- Built: `T12_*` in scenarios.py, `solve_t12`, `render_frontier.build_t12`, `graders/frontier.grade_t12`. The input gives each perception's amount, so no salary-day convention is needed.
- Every employee gets an aguinaldo, as LFT requires in December. E3 is part-time (7,200.00 plus 3,600.00 aguinaldo) so that its ISR (433.16) is below the subsidy (535.65): the subsidy is credited only up to the ISR and nothing is paid in cash. No full-time worker can show this in 2026, since the ISR on the minimum wage (669.31) is already above the subsidy.
- 2026 tariff (Annex 8 B.V) changed from 2025: for example the 10.88% bracket now starts at 7,168.52 with a fixed fee of 420.95.
- E1 (minimum wage): LISR 93-I exempts benefits of minimum-wage workers at the legal minimums, so the 15-day aguinaldo is exempt in full; with only the minimum wage taxable, art. 96 says no ISR is withheld. Reference: aguinaldo exempt, ISR 669.31 by the tariff, withheld 0. Also accepted (`best_match`): aguinaldo exempt up to 30 UMA (93-XIV), and the tariff less the subsidy (133.66, or 133.09 with 536.22). Raised by a side review and confirmed by the author (decision 3 above; rulebook verification row 16).
- Deviation from the spec: the instruction says the employer does not use RLISR art. 174, instead of accepting art. 174 for E5. Art. 174 also covers the vacation premium and the other aguinaldos, and its interaction with the subsidy limit is not settled, so accepting it fairly would need many alternatives. Confirmed by the author: the procedure is optional for the employer ("podrá optar"), and in practice employers simulate both methods and choose one; the instruction states that this employer does not use it, so art. 96 is the only correct answer. The task therefore does not test art. 174.
- E6 added (author request): paid 9,900.00, above the minimum wage, so its withholding is unambiguous: taxable 11,330.70 (salary plus the aguinaldo above 30 UMA), just under the 11,492.66 limit; ISR 873.80 less subsidy 535.65 = 338.15 withheld (337.58 with 536.22).
- Graded per employee: perception count, ImporteGravado and ImporteExento per TipoPercepcion (001, 002, 019, 021), TotalGravado, TotalExento, isr_tarifa, subsidio_aplicado, isr_retenido, subsidio_en_efectivo; 87 checks in all.
