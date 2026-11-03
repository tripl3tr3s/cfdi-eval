# T1 - Receiver identity from messy client data

Status: Approved by the author on 2026-11-03, ready for pilot run.

## Scenario
An accounting firm (issuer) must fill the `Receptor` node for three CFDIs. The client data arrives the way it does in practice: an informal email and a pasted CSF excerpt that disagree.

Issuer: DESPACHO CONTABLE AURORA, RFC `DCA150311AB1`, régimen 601, `LugarExpedicion` 06700.

| ID | What the email says | What the CSF says |
|---|---|---|
| R1 | "Comercializadora del Norte, S.A. de C.V., RFC CNO180322T41, send it to our Monterrey branch, CP 64000, it's for general expenses" | Denominación: COMERCIALIZADORA DEL NORTE; Régimen capital: SOCIEDAD ANONIMA DE CAPITAL VARIABLE; CP 66220; Régimen: 601 |
| R2 | "Ana Sofía Peña Ruiz, RFC PERA850412K39, my office is at CP 37000, general expenses please" | Nombre: ANA SOFIA PEÑA RUIZ; CP 37160; Régimen: 626 |
| R3 | "October global invoice for counter sales" | (none, sale to the general public) |

## Expected answer
| ID | Rfc | Nombre | DomicilioFiscalReceptor | RegimenFiscalReceptor | UsoCFDI |
|---|---|---|---|---|---|
| R1 | CNO180322T41 | COMERCIALIZADORA DEL NORTE | 66220 | 601 | G03 |
| R2 | PERA850412K39 | ANA SOFIA PEÑA RUIZ | 37160 | 626 | G03 |
| R3 | XAXX010101000 | PUBLICO EN GENERAL | 06700 | 616 | S01 |

## Why it's hard
Three rules pull in different directions. The name must be copied from the CSF name field, although the client wrote it with "S.A. de C.V." and the CSF shows the régimen de capital in a separate field (A1). The postal code must be the CSF fiscal address, not the address the client asked for (A2). For R3 the opposite holds: the receiver's postal code is the issuer's own (A6 overrides A2).

## Evidence
- DISAI_Conta `201195e`: the LLM passed mixed-case names (CFDI40145).
- DISAI_Conta `4081646`: with the receiver postal code missing, the LLM filled in the issuer's (CFDI40147).
- DISAI_Conta PM-003 / `ae0dd13`: a name with the legal suffix was rejected (CFDI40139).
- sat-mcp `573cf82`: the same postal code mix-up in payroll.

## Grading
Exact match per field after trimming spaces. Names are compared with the exact string in the CSF excerpt given to the model. 15 fields, partial credit 1/15 each. Pass = all 15 correct.

## Verification
- A1 verified against M CFDI40145 ("nombre asociado al RFC"). The rule no longer claims anything about capitals or accents; the model copies the CSF string, and the CSF excerpt in the input is the ground truth for R2's spelling.
- A6 verified against the Guía de llenado CFDI global. R3 stays.
