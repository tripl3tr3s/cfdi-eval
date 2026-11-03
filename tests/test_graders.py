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
