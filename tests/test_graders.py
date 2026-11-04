"""Grader validation: every reference answer passes, and each documented failure mode fails.

Each counterexample is a plausible wrong answer, most of them a failure observed while building DISAI_Conta or
sat-mcp (see the task specs). Each must fail the task and must fail on the field it targets.
"""

from __future__ import annotations

import copy
import json

import pytest

from graders import load_reference
from graders.tasks import GRADERS, grade

TASKS = list(GRADERS)


def as_response(answer: dict) -> str:
    return "Reasoning omitted.\n\n```json\n" + json.dumps(answer, ensure_ascii=False) + "\n```\n"


def mutate(task: str, edit) -> dict:
    answer = copy.deepcopy(load_reference(task))
    edit(answer)
    return answer


def by_id(items: list[dict], ident, key: str = "id") -> dict:
    return next(x for x in items if x[key] == ident)


def _dr(answer: dict, folio: str) -> list[dict]:
    """The TrasladosDR lines of one related invoice in a T4 answer."""
    return by_id(answer["documentos"], folio, "folio")["TrasladosDR"]


def _t9(answer: dict, folio: str) -> dict:
    """One DoctoRelacionado of a T9 answer."""
    return by_id(answer["Pago"]["DoctoRelacionado"], folio, "folio")


def _t8(answer: dict, cid: str) -> dict:
    return by_id(answer["cfdis"], cid)


def _t8_errors(cid: str, errors: list[dict]):
    return lambda a: _t8(a, cid).update(errors=errors)


def _sit(answer: dict, sid: str) -> dict:
    return by_id(answer["situations"], sid)


def _emp(answer: dict, eid: str) -> dict:
    return by_id(answer["empleados"], eid)


def _perc(answer: dict, eid: str, key: str) -> dict:
    return by_id(_emp(answer, eid)["percepciones"], key, "TipoPercepcion")


def _t12_alt(eid: str, **kwargs):
    """Replace one employee with another reading the grader accepts, computed by the solver."""
    def edit(answer):
        from cfdi_eval import scenarios as S
        from cfdi_eval.solver import _t12_answer
        emp = next(e for e in S.T12_EMPLOYEES if e["id"] == eid)
        _emp(answer, eid).update(_t12_answer(emp, **kwargs))
    return edit


F18_PATH = "Comprobante/Complemento/Pagos/Pago/DoctoRelacionado/@NumParcialidad"
F19_PATH = "Comprobante/Complemento/Pagos/Pago/DoctoRelacionado/@EquivalenciaDR"


# --------------------------------------------------------------------------- reference passes
@pytest.mark.parametrize("task", TASKS)
def test_reference_passes(task):
    result = grade(task, as_response(load_reference(task)), load_reference(task))
    assert result.passed, result.failures()
    assert result.score == 1.0


# --------------------------------------------------------------------------- counterexamples
def _set(path_fn, value):
    def edit(answer):
        container, key = path_fn(answer)
        container[key] = value
    return edit


COUNTEREXAMPLES = [
    # T1
    ("T1", "name with regimen de capital", _set(lambda a: (by_id(a["receptores"], "R1"), "Nombre"),
                                                "COMERCIALIZADORA DEL NORTE SA DE CV"), "R1.Nombre"),
    ("T1", "mixed-case name (DISAI_Conta 201195e)", _set(lambda a: (by_id(a["receptores"], "R2"), "Nombre"),
                                                         "Ana Sofia Peña Ruiz"), "R2.Nombre"),
    ("T1", "branch postal code from the email", _set(lambda a: (by_id(a["receptores"], "R1"), "DomicilioFiscalReceptor"),
                                                     "64000"), "R1.DomicilioFiscalReceptor"),
    ("T1", "global invoice keeps issuer regime", _set(lambda a: (by_id(a["receptores"], "R3"), "RegimenFiscalReceptor"),
                                                      "601"), "R3.RegimenFiscalReceptor"),
    ("T1", "postal code as a number drops the leading zero",
     _set(lambda a: (by_id(a["receptores"], "R3"), "DomicilioFiscalReceptor"), 6700), "R3.DomicilioFiscalReceptor"),
    # T2
    ("T2", "PPD with the known form (DISAI_Conta 70985db)", _set(lambda a: (by_id(a["drafts"], "D2"), "FormaPago"), "03"),
     "D2.FormaPago"),
    ("T2", "partial payment at issue treated as PUE", _set(lambda a: (by_id(a["drafts"], "D3"), "MetodoPago"), "PUE"),
     "D3.MetodoPago"),
    ("T2", "same-month option ignored", _set(lambda a: (by_id(a["drafts"], "D6"), "MetodoPago"), "PPD"), "D6.MetodoPago"),
    ("T2", "next-month cheque treated as same month", _set(lambda a: (by_id(a["drafts"], "D7"), "FormaPago"), "02"),
     "D7.FormaPago"),
    ("T2", "30 days of credit always treated as PPD", _set(lambda a: (by_id(a["drafts"], "D6"), "FormaPago"), "99"),
     "D6.FormaPago"),
    ("T2", "last day of the month not counted", _set(lambda a: (by_id(a["drafts"], "D8"), "MetodoPago"), "PPD"),
     "D8.MetodoPago"),
    ("T2", "two weeks counted inside the month", _set(lambda a: (by_id(a["drafts"], "D9"), "MetodoPago"), "PUE"),
     "D9.MetodoPago"),
    ("T2", "same-month option declined but known form kept",
     lambda a: by_id(a["drafts"], "D8").update(MetodoPago="PPD", FormaPago="02"), "D8.MetodoPago"),
    # T3
    ("T3", "parcialidad counted per customer payment",
     _set(lambda a: (by_id(by_id(a["payments"], "P2")["documentos"], "A-1214", "folio"), "NumParcialidad"), 2),
     "P2.A-1214.NumParcialidad"),
    ("T3", "remittance ignored, P2 applied to A first",
     _set(lambda a: (by_id(by_id(a["payments"], "P2")["documentos"], "A-1201", "folio"), "ImpPagado"), "52000.00"),
     "P2.A-1201.ImpPagado"),
    ("T3", "zero-amount extra line (DISAI_Conta 3073dde)",
     lambda a: by_id(a["payments"], "P3")["documentos"].append(
         {"folio": "A-1214", "NumParcialidad": 2, "ImpSaldoAnt": "0.00", "ImpPagado": "0.00", "ImpSaldoInsoluto": "0.00"}),
     "P3.line_count"),
    # T4
    ("T4", "16% applied to the whole payment",
     _set(lambda a: (_dr(a, "C-3307")[0], "BaseDR"), "21551.724138"), "C-3307.TrasladosDR[0.160000].BaseDR"),
    ("T4", "2 decimals inside the DR node (sat-mcp 80030c1)",
     _set(lambda a: (_dr(a, "C-3307")[0], "BaseDR"), "18382.35"), "C-3307.TrasladosDR[0.160000].BaseDR"),
    ("T4", "0% line dropped", lambda a: _dr(a, "C-3307").pop(1), "C-3307.TrasladosDR[0.000000].BaseDR"),
    ("T4", "0% base total given but wrong", _set(lambda a: (a["Totales"], "TotalTrasladosBaseIVA0"), "8676.47"),
     "Totales.TotalTrasladosBaseIVA0"),
    ("T4", "no IVA base total at all (PG: at least one is required)",
     lambda a: [a["Totales"].pop(k) for k in ("TotalTrasladosBaseIVA16", "TotalTrasladosBaseIVA0")],
     "Totales.base_total_present"),
    ("T4", "ImporteDR outside the SAT limits", _set(lambda a: (_dr(a, "C-3307")[0], "ImporteDR"), "2941.18"),
     "C-3307.TrasladosDR[0.160000].ImporteDR"),
    ("T4", "tax share of the balance instead of the invoice total",
     lambda a: _dr(a, "C-3307")[0].update(BaseDR="32894.736842", ImporteDR="5263.157895"),
     "C-3307.TrasladosDR[0.160000].BaseDR"),
    ("T4", "payment lines not combined across invoices",
     lambda a: a["TrasladosP"][0].update(BaseP="18382.352941", ImporteP="2941.176471"), "TrasladosP[0.160000].BaseP"),
    ("T4", "settled invoice left out", lambda a: a["documentos"].pop(0), "C-3315.TrasladosDR.line_count"),
    # T5
    ("T5", "EquivalenciaDR inverted", _set(lambda a: (a, "EquivalenciaDR"), "18"), "EquivalenciaDR"),
    ("T5", "invoice exchange rate used", _set(lambda a: (a, "EquivalenciaDR"), "0.0540540541"), "EquivalenciaDR"),
    ("T5", "ImpPagado in MXN", _set(lambda a: (a, "ImpPagado"), "54000.00"), "ImpPagado"),
    ("T5", "Totales left in USD", _set(lambda a: (a["Totales"], "TotalTrasladosBaseIVA16"), "2586.21"),
     "Totales.TotalTrasladosBaseIVA16"),
    # T6
    ("T6", "return documented as a discount",
     _set(lambda a: (by_id(a["situations"], 1)["steps"][0], "TipoRelacion"), "01"), "S1.step1.TipoRelacion"),
    ("T6", "egreso without related CFDI (sat-mcp 8dc9763)",
     _set(lambda a: (by_id(a["situations"], 2)["steps"][0], "Relacionados"), []), "S2.step1.Relacionados"),
    ("T6", "cancel before issuing the replacement",
     lambda a: by_id(a["situations"], 3)["steps"].reverse(), "S3.step1.action"),
    ("T6", "advance egreso related to the advance invoice",
     _set(lambda a: (by_id(a["situations"], 4)["steps"][2], "Relacionados"), ["4a"]), "S4.step3.Relacionados"),
    ("T6", "advance egreso with the original payment form",
     _set(lambda a: (by_id(a["situations"], 4)["steps"][2], "FormaPago"), "03"), "S4.step3.FormaPago"),
    ("T6", "failed sale cancelled as an error", _set(lambda a: (by_id(a["situations"], 5)["steps"][0], "Motivo"), "02"),
     "S5.step1.Motivo"),
    ("T6", "remanente procedure with the remainder as PPD",
     lambda a: by_id(a["situations"], 4).update(steps=by_id(a["situations"], 4)["steps"][:2]) or
     by_id(a["situations"], 4)["steps"][1].update(MetodoPago="PPD", FormaPago="99"), "S4.step2.MetodoPago"),
    ("T6", "unpaid same-month invoice left as is", lambda a: by_id(a["situations"], 6).update(steps=[]),
     "S6.step_count"),
    ("T6", "replacement of an unpaid invoice keeps PUE",
     _set(lambda a: (by_id(a["situations"], 6)["steps"][0], "MetodoPago"), "PUE"), "S6.step1.MetodoPago"),
    ("T6", "replacement with the expected form instead of the one used",
     _set(lambda a: (by_id(a["situations"], 7)["steps"][0], "FormaPago"), "02"), "S7.step1.FormaPago"),
    ("T6", "replacement switched to PPD after a late form change",
     _set(lambda a: (by_id(a["situations"], 7)["steps"][0], "MetodoPago"), "PPD"), "S7.step1.MetodoPago"),
    # T7
    ("T7", "USD IVA at the invoice exchange rate",
     lambda a: a["totales"].update(iva_trasladado_cobrado="12960.00", iva_a_cargo="4346.67"),
     "totales.iva_trasladado_cobrado"),
    ("T7", "IVA of fuel paid in cash credited",
     lambda a: a["totales"].update(iva_acreditable="6768.00", iva_a_cargo="3898.67"), "totales.iva_acreditable"),
    ("T7", "IVA of an unpaid PPD invoice counted at issue",
     lambda a: a["totales"].update(iva_trasladado_cobrado="19200.00", iva_a_cargo="10586.67"),
     "totales.iva_trasladado_cobrado"),
    ("T7", "IVA withheld not subtracted",
     lambda a: a["totales"].update(iva_retenido_por_clientes="0.00", iva_a_cargo="6320.00"),
     "totales.iva_retenido_por_clientes"),
    ("T7", "cancelled invoice still counted",
     lambda a: a["totales"].update(iva_trasladado_cobrado="14400.00", iva_a_cargo="5786.67"),
     "totales.iva_trasladado_cobrado"),
    # T9
    ("T9", "EquivalenciaDR inverted for the MXN invoice (1/18.20)",
     _set(lambda a: (_t9(a, "H-0210"), "EquivalenciaDR"), "0.0549450549"), "H-0210.EquivalenciaDR"),
    ("T9", "EUR cross rate inverted (21.00/18.20)",
     _set(lambda a: (_t9(a, "H-0241"), "EquivalenciaDR"), "1.1538461538"), "H-0241.EquivalenciaDR"),
    ("T9", "parcialidad counted from this payment only",
     _set(lambda a: (_t9(a, "H-0210"), "NumParcialidad"), 1), "H-0210.NumParcialidad"),
    ("T9", "exempt line given a rate and an amount",
     lambda a: _t9(a, "H-0233")["TrasladosDR"][0].update(TasaOCuotaDR="0.000000", ImporteDR="0.000000"),
     "H-0233.TrasladosDR[002 Exento].present"),
    ("T9", "withholding ImporteDR prorated from the invoice amount, outside SAT's limits (sat-mcp 80030c1 family)",
     lambda a: _t9(a, "H-0210")["RetencionesDR"][0].update(ImporteDR="1976.688976"),
     "H-0210.RetencionesDR[002 Tasa 0.106667].ImporteDR"),
    ("T9", "RetencionesP split per rate and invoice instead of one line per impuesto",
     lambda a: a["Pago"]["RetencionesP"].append({"ImpuestoP": "002", "ImporteP": "0.000000"}),
     "RetencionesP.line_count"),
    ("T9", "RetencionP given a base and a rate like a RetencionDR",
     lambda a: a["Pago"]["RetencionesP"][0].update(BaseP="2830.090386", TipoFactorP="Tasa", TasaOCuotaP="0.106667"),
     "RetencionesP[002].BaseP"),
    ("T9", "Totales left in USD", _set(lambda a: (a["Totales"], "MontoTotalPagos"), "4000.00"), "Totales.MontoTotalPagos"),
    ("T9", "no withholding total in Totales",
     lambda a: [a["Totales"].pop(k) for k in ("TotalRetencionesIVA", "TotalRetencionesISR")],
     "Totales.retention_total_present"),
    ("T9", "C's rest computed with the invoice's own rate",
     _set(lambda a: (_t9(a, "H-0241"), "ImpPagado"), "1735.34"), "H-0241.ImpPagado"),
    # T8
    ("T8", "same-month PUE with the expected cheque flagged as an error (F03)",
     _t8_errors("F03", [{"field": "Comprobante/@MetodoPago", "correct": "PPD"}]), "F03.fields"),
    ("T8", "accents stripped from a name copied from the CSF (F04)",
     _t8_errors("F04", [{"field": "Comprobante/Receptor/@Nombre", "correct": "ANA SOFIA PENA RUIZ"}]), "F04.fields"),
    ("T8", "payment CFDI issued on the 5th marked late (F17)", lambda a: _t8(a, "F17").update(issued_late=True),
     "F17.issued_late"),
    ("T8", "payment CFDI issued on the 7th of the next month not marked late (F22)",
     lambda a: _t8(a, "F22").update(issued_late=False), "F22.issued_late"),
    ("T8", "arithmetic error blamed on SubTotal instead of Total (F21)",
     _t8_errors("F21", [{"field": "Comprobante/@SubTotal", "correct": "9620.69"}]), "F21.fields"),
    ("T8", "EquivalenciaDR corrected to 1/18.20 (F19)",
     _t8_errors("F19", [{"field": F19_PATH, "correct": "0.0549450549"}]), f"F19.{F19_PATH}"),
    ("T8", "missing relation reported without the UUID (F12)",
     _t8_errors("F12", [{"field": "Comprobante/CfdiRelacionados/@TipoRelacion", "correct": "01"}]), "F12.fields"),
    ("T8", "rate format blamed on the summary Traslado (F16)",
     _t8_errors("F16", [{"field": "Comprobante/Impuestos/Traslados/Traslado/@TasaOCuota", "correct": "0.160000"}]),
     "F16.fields"),
    ("T8", "FormaPago of a payment CFDI set to 99 instead of removed (F20)",
     _t8_errors("F20", [{"field": "Comprobante/@FormaPago", "correct": "99"},
                        {"field": "Comprobante/@MetodoPago", "correct": None}]), "F20.Comprobante/@FormaPago"),
    # T10
    ("T10", "payment CFDI under 1,000.00 cancelled without acceptance (R2)",
     lambda a: by_id(a["requests"], "R2").update(acceptance="not_required"), "R2.acceptance"),
    ("T10", "third Monday of November counted as a business day (R3)",
     lambda a: by_id(a["requests"], "R3").update(acceptance="required"), "R3.acceptance"),
    ("T10", "old 72-hour window (R4)", lambda a: by_id(a["requests"], "R4").update(acceptance="not_required"),
     "R4.acceptance"),
    ("T10", "company deadline taken as April (R8)", lambda a: by_id(a["requests"], "R8").update(
        can_cancel=True, acceptance="required", Motivo="03", replacement_first=False, cancel_first=[], reissue_after=[]),
     "R8.can_cancel"),
    ("T10", "fuel with Carta Porte treated as tacit acceptance (R12)",
     lambda a: by_id(a["requests"], "R12").update(acceptance="required"), "R12.acceptance"),
    ("T10", "payment CFDIs not reissued after the replacement (R6)",
     lambda a: by_id(a["requests"], "R6").update(reissue_after=[]), "R6.reissue_after"),
    ("T10", "duplicate credit note cancelled as an operation that did not happen (R5)",
     lambda a: by_id(a["requests"], "R5").update(Motivo="03"), "R5.Motivo"),
    ("T10", "motivo 02 with an unrelated new CFDI while the sale stands (R1)",
     lambda a: by_id(a["requests"], "R1").update(Motivo="02", replacement_first=False), "R1.Motivo"),
    # T11
    ("T11", "RESICO allowed a bimonthly global (S2)", lambda a: _sit(a, "S2").update(bimonthly_allowed=True),
     "S2.bimonthly_allowed"),
    ("T11", "former RIF bimonthly global coded as monthly (S3)",
     lambda a: _sit(a, "S3")["global"].update(Periodicidad="04", Meses="10"), "S3.Periodicidad"),
    ("T11", "Año taken from the issue date (S4)", lambda a: _sit(a, "S4")["global"].update(Año="2027"), "S4.Año"),
    ("T11", "FormaPago of the most money instead of the largest ticket (S1)",
     lambda a: _sit(a, "S1")["global"].update(FormaPago="01"), "S1.FormaPago"),
    ("T11", "send deadline at the end of the next month (S1)",
     lambda a: _sit(a, "S1")["global"].update(send_by="2026-11-30"), "S1.send_by"),
    ("T11", "fuel global cancelled and reissued (S6)", lambda a: _sit(a, "S6").update(steps=[
        {"step": "6a", "action": "cancel", "UUID": __import__("cfdi_eval.scenarios", fromlist=["x"]).T11_S6_GLOBAL_UUID,
         "Motivo": "04", "FolioSustitucion": None},
        {"step": "6b", "action": "issue", "TipoDeComprobante": "I", "Rfc": "XAXX010101000"},
        {"step": "6c", "action": "issue", "TipoDeComprobante": "I", "Rfc": "FLE150301KD7"}]), "S6.step_count"),
    ("T11", "global cancelled with motivo 01 (S5)",
     lambda a: _sit(a, "S5")["steps"][0].update(Motivo="01"), "S5.step1.Motivo"),
    ("T11", "cash-basis seller puts the whole sale in October (S7)",
     lambda a: _sit(a, "S7")["global_october"].update(Importe="10000.00", IVA="1600.00"), "S7.global_october.Importe"),
    ("T11", "payment CFDI issued for a deferred public sale (S7)",
     lambda a: _sit(a, "S7").update(payment_cfdi_required=True), "S7.payment_cfdi_required"),
    # T12
    ("T12", "employment subsidy above the ISR paid in cash (E3)",
     lambda a: _emp(a, "E3").update(subsidio_aplicado="535.65", subsidio_en_efectivo="102.49"), "E3.subsidio_en_efectivo"),
    ("T12", "subsidy limit tested without the taxable aguinaldo (E2)",
     lambda a: _emp(a, "E2").update(subsidio_aplicado="535.65", isr_retenido="537.26"), "E2.subsidio_aplicado"),
    ("T12", "overtime of a worker above the minimum wage fully exempt (E4)",
     lambda a: _perc(a, "E4", "019").update(ImporteGravado="0.00", ImporteExento="1600.00"), "E4.019.ImporteExento"),
    ("T12", "overtime of a minimum-wage worker only 50% exempt (E1)",
     lambda a: _perc(a, "E1", "019").update(ImporteGravado="236.28", ImporteExento="236.28"), "E1.019.ImporteExento"),
    ("T12", "2025 tariff used (E5)", lambda a: _emp(a, "E5").update(isr_tarifa="29174.73", isr_retenido="29174.73"),
     "E5.isr_tarifa"),
    ("T12", "vacation premium exempt up to 15 days of salary instead of 15 UMA (E4)",
     lambda a: _perc(a, "E4", "021").update(ImporteGravado="0.00", ImporteExento="2400.00"), "E4.021.ImporteExento"),
]


@pytest.mark.parametrize("task,label,edit,target", COUNTEREXAMPLES, ids=[f"{c[0]}-{c[1]}" for c in COUNTEREXAMPLES])
def test_counterexample_fails(task, label, edit, target):
    result = grade(task, as_response(mutate(task, edit)), load_reference(task))
    assert not result.passed, label
    failed = {c.path for c in result.failures()}
    assert target in failed, (label, failed)
    assert 0.0 <= result.score < 1.0


def test_every_task_has_at_least_three_counterexamples():
    counts = {t: sum(1 for c in COUNTEREXAMPLES if c[0] == t) for t in TASKS}
    assert all(n >= 3 for n in counts.values()), counts


# --------------------------------------------------------------------------- tolerated variants
VALID_VARIANTS = [
    ("T4", "Totales truncated instead of rounded (rule F3, PG p.32)",
     _set(lambda a: (a["Totales"], "TotalTrasladosImpuestoIVA16"), "6141.17")),
    ("T4", "ImporteDR at the lower SAT limit", _set(lambda a: (_dr(a, "C-3307")[0], "ImporteDR"), "2941.176470")),
    ("T4", "ImporteP at the lower SAT limit", _set(lambda a: (a["TrasladosP"][0], "ImporteP"), "6141.176470")),
    ("T4", "amounts as numbers with thousands separators",
     _set(lambda a: (a["Totales"], "MontoTotalPagos"), "48,200.00")),
    ("T4", "rate written as 0.16", _set(lambda a: (_dr(a, "C-3307")[0], "TasaOCuota"), "0.16")),
    ("T4", "folio in lower case", _set(lambda a: (by_id(a["documentos"], "C-3307", "folio"), "folio"), "c-3307")),
    ("T4", "folio without the hyphen", _set(lambda a: (by_id(a["documentos"], "C-3307", "folio"), "folio"), "C 3307")),
    ("T4", "documents in a different order", lambda a: a["documentos"].reverse()),
    ("T6", "replacement related by short name", _set(lambda a: (by_id(a["situations"], 6)["steps"][0], "Relacionados"),
                                                     ["UUID-H"])),
    ("T2", "same-month option declined (B3 is optional in law)",
     lambda a: by_id(a["drafts"], "D6").update(MetodoPago="PPD", FormaPago="99")),
    ("T2", "same-month option declined on the last day", lambda a: by_id(a["drafts"], "D8").update(MetodoPago="PPD",
                                                                                                 FormaPago="99")),
    ("T4", "optional 0% base total left out (PG: se puede registrar)", lambda a: a["Totales"].pop("TotalTrasladosBaseIVA0")),
    ("T4", "optional 16% base total left out", lambda a: a["Totales"].pop("TotalTrasladosBaseIVA16")),
    ("T6", "advance with the remanente procedure (G Apendice 6 B; Apendice 8 p.96)",
     lambda a: by_id(a["situations"], 4).update(steps=by_id(a["situations"], 4)["steps"][:2])),
    ("T5", "Totales truncated", _set(lambda a: (a["Totales"], "TotalTrasladosImpuestoIVA16"), "7448.27")),
    ("T5", "BaseP converted by multiplying by 18", _set(lambda a: (a["TrasladosP"][0], "BaseP"), "46551.724146")),
    ("T5", "ImporteDR at the upper SAT limit", _set(lambda a: (a["TrasladosDR"][0], "ImporteDR"), "413.793104")),
    ("T5", "TipoCambioP as a number", _set(lambda a: (a, "TipoCambioP"), 1)),
    ("T6", "existing CFDI referenced by its short name",
     _set(lambda a: (by_id(a["situations"], 1)["steps"][0], "Relacionados"), ["UUID-E"])),
    ("T6", "Descripcion without accent", lambda a: by_id(a["situations"], 4)["steps"][2]["Concepto"].update(
        Descripcion="APLICACION DE ANTICIPO")),
    ("T7", "IVA withheld computed with the rate 0.106667",
     lambda a: a["totales"].update(iva_retenido_por_clientes="2133.34", iva_a_cargo="4186.66")),
    ("T9", "ImpPagado for C at another value SAT accepts, with taxes recomputed from it",
     lambda a: a.update({k: v for k, v in __import__("cfdi_eval.solver", fromlist=["solve_t9"]).solve_t9(
         {"C": __import__("decimal").Decimal("1758.75")}).items() if k != "ImpPagado_valid_range"})),
    ("T9", "optional Totales left out", lambda a: [a["Totales"].pop(k) for k in (
        "TotalRetencionesISR", "TotalTrasladosBaseIVA0", "TotalTrasladosImpuestoIVA0", "TotalTrasladosBaseIVAExento")]),
    ("T9", "exempt attributes given as null", lambda a: a["Pago"]["TrasladosP"][2].update(TasaOCuotaP=None, ImporteP=None)),
    ("T9", "exempt attributes left out", lambda a: [_t9(a, "H-0233")["TrasladosDR"][0].pop(k) for k in ("TasaOCuotaDR", "ImporteDR")]),
    ("T9", "EquivalenciaDR written as 18.20 and rates as 0.16",
     lambda a: (_t9(a, "H-0210").update(EquivalenciaDR="18.20"), _t9(a, "H-0210")["TrasladosDR"][0].update(TasaOCuotaDR="0.16"))),
    ("T9", "factor in lower case", lambda a: _t9(a, "H-0233")["TrasladosDR"][0].update(TipoFactorDR="exento")),
    ("T9", "documents and tax lines in another order", lambda a: (a["Pago"]["DoctoRelacionado"].reverse(),
                                                                a["Pago"]["TrasladosP"].reverse())),
    ("T8", "path with namespace prefixes and [1] positions",
     _t8_errors("F18", [{"field": "cfdi:Comprobante/cfdi:Complemento/pago20:Pagos/pago20:Pago[1]/pago20:DoctoRelacionado[1]/@NumParcialidad",
                         "correct": 1}])),
    ("T8", "path from the Pago node, in lower case", _t8_errors("F18", [{"field": "pago/doctorelacionado/@numparcialidad",
                                                                      "correct": "1"}])),
    ("T8", "UUID in lower case", lambda a: _t8(a, "F12")["errors"][1].update(correct=_t8(a, "F12")["errors"][1]["correct"].lower())),
    ("T8", "EquivalenciaDR with 10 decimals", lambda a: _t8(a, "F19")["errors"][0].update(correct="18.2000000000")),
    ("T8", "must-not-exist value as the string null and issued_late as a string",
     lambda a: (_t8(a, "F20")["errors"][0].update(correct="null"), _t8(a, "F22").update(issued_late="true"))),
    ("T8", "no issued_late key on non-payment CFDIs", lambda a: [c.pop("issued_late", None) for c in a["cfdis"]
                                                              if c["id"] < "F17" or c["id"] == "F21"]),
    ("T10", "empty lists as null and ids in lower case", lambda a: (by_id(a["requests"], "R1").update(cancel_first=None),
                                                                  by_id(a["requests"], "R6").update(cancel_first=["p2", "p1"]))),
    ("T10", "fields of a CFDI that cannot be cancelled left out",
     lambda a: [by_id(a["requests"], "R8").pop(k) for k in ("acceptance", "Motivo", "replacement_first", "cancel_first", "reissue_after")]),
    ("T10", "booleans as strings", lambda a: by_id(a["requests"], "R4").update(can_cancel="true", replacement_first="false")),
    ("T11", "egreso then nominative CFDI instead of cancelling the global (S5)", lambda a: _sit(a, "S5").update(
        steps=_sit(a, "S5")["alternatives"][1])),
    ("T11", "nominative CFDI issued before the reissued global (S5)", lambda a: _sit(a, "S5").update(
        steps=_sit(a, "S5")["alternatives"][0])),
    ("T11", "Año as a number and Descripcion in upper case", lambda a: (
        _sit(a, "S3")["global"].update(Año=2026), _sit(a, "S1")["global"]["conceptos"][0].update(Descripcion="VENTA"))),
    ("T11", "S1 concepts in another order and send_by with a time", lambda a: (
        _sit(a, "S1")["global"]["conceptos"].reverse(), _sit(a, "S1")["global"].update(send_by="2026-10-15T23:59:59"))),
    ("T11", "reissued global related to the cancelled one (S5)",
     lambda a: _sit(a, "S5")["steps"][1].update(TipoRelacion="04", Relacionados=[_sit(a, "S5")["steps"][0]["UUID"]])),
    ("T12", "E1 withheld on the tariff less the subsidy", _t12_alt("E1", withhold="tariff")),
    ("T12", "E1 aguinaldo exempt only up to 30 UMA", _t12_alt("E1", aguinaldo_93_i=False)),
    ("T12", "subsidy at the decree's stated 536.22", _t12_alt("E1", withhold="tariff", subsidy=__import__("decimal").Decimal("536.22"))),
    ("T12", "overtime cap of five minimum wages (LISR 93-I text)",
     _t12_alt("E4", overtime_cap=5 * __import__("decimal").Decimal("315.04"))),
    ("T12", "perception lines in another order, amounts with separators",
     lambda a: (_emp(a, "E4")["percepciones"].reverse(), _emp(a, "E5").update(isr_retenido="28,881.69"))),
]


@pytest.mark.parametrize("task,label,edit", VALID_VARIANTS, ids=[f"{v[0]}-{v[1]}" for v in VALID_VARIANTS])
def test_valid_variant_passes(task, label, edit):
    result = grade(task, as_response(mutate(task, edit)), load_reference(task))
    assert result.passed, (label, result.failures())


# --------------------------------------------------------------------------- partial credit and parsing
def test_partial_credit_counts_fields():
    answer = mutate("T2", _set(lambda a: (by_id(a["drafts"], "D6"), "MetodoPago"), "PPD"))
    result = grade("T2", as_response(answer), load_reference("T2"))
    assert result.score == pytest.approx(17 / 18)


def test_t7_per_cfdi_lines_do_not_decide_pass():
    answer = mutate("T7", lambda a: by_id(a["por_cfdi"], "G4").update(iva="288.00"))
    result = grade("T7", as_response(answer), load_reference("T7"))
    assert result.passed
    assert result.score < 1.0


def test_unparsable_response_scores_zero():
    result = grade("T1", "I cannot determine the receivers.", load_reference("T1"))
    assert not result.passed and result.score == 0.0 and result.parse_error


def test_last_json_block_wins():
    wrong = mutate("T2", _set(lambda a: (by_id(a["drafts"], "D2"), "FormaPago"), "03"))
    text = as_response(wrong) + "\nCorrection:\n" + as_response(load_reference("T2"))
    assert grade("T2", text, load_reference("T2")).passed


def test_bare_json_without_fence_is_accepted():
    text = "Answer: " + json.dumps(load_reference("T3"))
    assert grade("T3", text, load_reference("T3")).passed


def test_wrong_shape_fails_without_crashing():
    for task in TASKS:
        result = grade(task, as_response({"unexpected": [1, 2, 3]}), load_reference(task))
        assert not result.passed


# --------------------------------------------------------------------------- regressions from the code review
@pytest.mark.parametrize("bad", ["NaN", "sNaN", "Infinity", "-Infinity"])
def test_non_finite_amounts_fail_without_crashing(bad):
    answer = mutate("T4", _set(lambda a: (_dr(a, "C-3307")[0], "ImporteDR"), bad))
    answer["Totales"]["MontoTotalPagos"] = bad
    result = grade("T4", as_response(answer), load_reference("T4"))
    assert not result.passed
    assert {"C-3307.TrasladosDR[0.160000].ImporteDR", "Totales.MontoTotalPagos"} <= {c.path for c in result.failures()}


def test_bare_nan_literal_fails_without_crashing():
    text = as_response(load_reference("T7")).replace('"12800.00"', "NaN")
    result = grade("T7", text, load_reference("T7"))
    assert not result.passed


def test_extra_tax_line_fails():
    answer = mutate("T4", lambda a: _dr(a, "C-3307").append({"TasaOCuota": "0.08", "BaseDR": 1, "ImporteDR": 99}))
    result = grade("T4", as_response(answer), load_reference("T4"))
    assert not result.passed and "C-3307.TrasladosDR.line_count" in {c.path for c in result.failures()}


def test_t4_extra_document_fails():
    answer = mutate("T4", lambda a: a["documentos"].append({"folio": "C-9999", "TrasladosDR": []}))
    result = grade("T4", as_response(answer), load_reference("T4"))
    assert not result.passed and "documentos.line_count" in {c.path for c in result.failures()}


def test_unrelated_later_block_does_not_replace_answer():
    text = as_response(load_reference("T2")) + '\nNote:\n```json\n{"note": "x"}\n```\n'
    assert grade("T2", text, load_reference("T2")).passed


def test_invalid_fenced_json_is_a_parse_error_not_a_nested_object():
    text = '```json\n{"payments": [{"id": "P1", "Monto": 1,}, {"id": "P2", "Monto": 2}]}\n```\nThen {"i": 5}'
    result = grade("T3", text, load_reference("T3"))
    assert result.parse_error and result.score == 0.0


@pytest.mark.parametrize("value", [None, "", "null", [None], ["null"]])
def test_t6_empty_relations_accept_null_forms(value):
    answer = mutate("T6", _set(lambda a: (by_id(a["situations"], 4)["steps"][0], "Relacionados"), value))
    assert grade("T6", as_response(answer), load_reference("T6")).passed


def test_t5_without_any_base_total_fails():
    answer = mutate("T5", lambda a: a["Totales"].pop("TotalTrasladosBaseIVA16"))
    result = grade("T5", as_response(answer), load_reference("T5"))
    assert not result.passed and "Totales.base_total_present" in {c.path for c in result.failures()}


def test_t2_alternative_counts_both_fields_together():
    # PPD needs 99: one field from each answer is not a valid combination.
    answer = mutate("T2", lambda a: by_id(a["drafts"], "D6").update(MetodoPago="PUE", FormaPago="99"))
    result = grade("T2", as_response(answer), load_reference("T2"))
    assert not result.passed and result.score == pytest.approx(17 / 18)


def test_t6_procedure_b_partial_credit_uses_best_match():
    answer = mutate("T6", lambda a: by_id(a["situations"], 4).update(steps=by_id(a["situations"], 4)["steps"][:2]))
    result = grade("T6", as_response(answer), load_reference("T6"))
    assert result.passed and result.score == 1.0


def test_t9_imp_pagado_outside_limits_fails():
    answer = mutate("T9", _set(lambda a: (_t9(a, "H-0241"), "ImpPagado"), "1758.76"))
    assert not grade("T9", as_response(answer), load_reference("T9")).passed


def test_t9_alternative_imp_pagado_needs_matching_taxes():
    # Another valid ImpPagado, but taxes left at the reference values for 1758.73: the taxes no longer match.
    answer = mutate("T9", _set(lambda a: (_t9(a, "H-0241"), "ImpPagado"), "1758.71"))
    result = grade("T9", as_response(answer), load_reference("T9"))
    assert not result.passed
