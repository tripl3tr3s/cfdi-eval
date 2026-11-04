"""One deterministic grader per task. Each takes the parsed model answer and the reference answer
(reference/<task>.json) and returns a Grade. What each grader checks is stated in the task's instruction.txt.
"""

from __future__ import annotations

from cfdi_eval import scenarios as S
from cfdi_eval.money import importe_limits, to_decimal

from .common import (MISSING, Check, Grade, amount_check, code_check, count_check, find_by, get, int_check,
                     parse_answer, range_check, show, text_check)


def _dec_key(value: object) -> object:
    return to_decimal(value)


# --------------------------------------------------------------------------- T1, T2
def grade_t1(answer: dict, ref: dict) -> Grade:
    checks = []
    for exp in ref["receptores"]:
        got = find_by(get(answer, "receptores"), "id", exp["id"])
        for key in ("Rfc", "Nombre", "DomicilioFiscalReceptor", "RegimenFiscalReceptor", "UsoCFDI"):
            checks.append(code_check(f"{exp['id']}.{key}", exp[key], get(got, key)))
    return Grade("T1", tuple(checks))


def best_match(candidates: list[list[Check]]) -> list[Check]:
    """Checks against the closest of several valid answers: all-correct first, then the most fields right, then the
    first (the reference answer) on a tie. Used where the law allows more than one valid answer."""
    return max(candidates, key=lambda cs: (all(c.ok for c in cs), sum(c.ok for c in cs) / max(len(cs), 1),
                                           -candidates.index(cs)))


def grade_t2(answer: dict, ref: dict) -> Grade:
    checks = []
    for exp in ref["drafts"]:
        got = find_by(get(answer, "drafts"), "id", exp["id"])
        candidates = [exp, *exp.get("alternatives", [])]  # both fields are matched against the same candidate
        checks.extend(best_match([[code_check(f"{exp['id']}.{key}", cand[key], get(got, key))
                                   for key in ("MetodoPago", "FormaPago")] for cand in candidates]))
    return Grade("T2", tuple(checks))


# --------------------------------------------------------------------------- T3
def grade_t3(answer: dict, ref: dict) -> Grade:
    checks = []
    for exp_pay in ref["payments"]:
        pid = exp_pay["id"]
        got_pay = find_by(get(answer, "payments"), "id", pid)
        checks.append(amount_check(f"{pid}.Monto", exp_pay["Monto"], get(got_pay, "Monto"), "0.01"))
        got_docs = get(got_pay, "documentos")
        checks.append(count_check(f"{pid}.line_count", len(exp_pay["documentos"]), got_docs))
        for exp_doc in exp_pay["documentos"]:
            folio = exp_doc["folio"]
            got_doc = find_by(got_docs, "folio", folio, normalize=lambda v: str(v).strip().upper())
            base = f"{pid}.{folio}"
            checks.append(int_check(f"{base}.NumParcialidad", exp_doc["NumParcialidad"], get(got_doc, "NumParcialidad")))
            for key in ("ImpSaldoAnt", "ImpPagado", "ImpSaldoInsoluto"):
                checks.append(amount_check(f"{base}.{key}", exp_doc[key], get(got_doc, key), "0.01"))
    return Grade("T3", tuple(checks))


# --------------------------------------------------------------------------- T4, T5
def _tax_lines(checks: list[Check], node: str, exp_lines: list[dict], got_lines: object, base_key: str,
               importe_key: str, base_tol: str, importe_mode: str) -> None:
    checks.append(count_check(f"{node}.line_count", len(exp_lines), got_lines))
    for exp in exp_lines:
        rate = to_decimal(exp["TasaOCuota"])
        got = find_by(got_lines, "TasaOCuota", exp["TasaOCuota"], normalize=_dec_key)
        label = f"{node}[{exp['TasaOCuota']}]"
        checks.append(amount_check(f"{label}.{base_key}", exp[base_key], get(got, base_key), base_tol))
        if importe_mode == "limits":
            lower, upper = importe_limits(to_decimal(exp[base_key]), rate)
            checks.append(range_check(f"{label}.{importe_key}", lower, upper, get(got, importe_key)))
        else:
            checks.append(amount_check(f"{label}.{importe_key}", exp[importe_key], get(got, importe_key), importe_mode))


_OPTIONAL_TOTALES = ("TotalTrasladosBaseIVA16", "TotalTrasladosBaseIVA0")


def _totales(checks: list[Check], exp: dict, got: object) -> None:
    """The IVA base totals are optional in the standard (PG: "se puede registrar"), but when the payment carries
    IVA at least one must be present (PG, BaseP). An optional total that is given must be correct."""
    for key, value in exp.items():
        given = get(got, key)
        if key in _OPTIONAL_TOTALES and (given is MISSING or given is None):
            continue
        checks.append(amount_check(f"Totales.{key}", value, given, "0.01"))
    expected_bases = [k for k in _OPTIONAL_TOTALES if k in exp]
    if expected_bases:
        present = [k for k in expected_bases if get(got, k) not in (MISSING, None)]
        checks.append(Check("Totales.base_total_present", "at least one of " + ", ".join(expected_bases),
                            show(present), bool(present)))


def _folio_key(value: object) -> str:
    """Folios match ignoring case, spaces and hyphens: "C-3307", "c 3307" and "C3307" are the same invoice."""
    return str(value).upper().replace("-", "").replace(" ", "")


def grade_t4(answer: dict, ref: dict) -> Grade:
    checks: list[Check] = []
    got_docs = get(answer, "documentos")
    checks.append(count_check("documentos.line_count", len(ref["documentos"]), got_docs))
    for exp_doc in ref["documentos"]:
        folio = exp_doc["folio"]
        got_doc = find_by(got_docs, "folio", folio, normalize=_folio_key)
        _tax_lines(checks, f"{folio}.TrasladosDR", exp_doc["TrasladosDR"], get(got_doc, "TrasladosDR"), "BaseDR",
                   "ImporteDR", "0.000002", "limits")
    _tax_lines(checks, "TrasladosP", ref["TrasladosP"], get(answer, "TrasladosP"), "BaseP", "ImporteP",
               "0.000002", "limits")
    _totales(checks, ref["Totales"], get(answer, "Totales"))
    return Grade("T4", tuple(checks))


def grade_t5(answer: dict, ref: dict) -> Grade:
    checks: list[Check] = []
    for key in ("MonedaP", "MonedaDR"):
        checks.append(code_check(key, ref[key], get(answer, key)))
    checks.append(amount_check("TipoCambioP", ref["TipoCambioP"], get(answer, "TipoCambioP"), "0"))
    checks.append(amount_check("EquivalenciaDR", ref["EquivalenciaDR"], get(answer, "EquivalenciaDR"), "0.0000000001"))
    checks.append(int_check("NumParcialidad", ref["NumParcialidad"], get(answer, "NumParcialidad")))
    for key in ("Monto", "ImpSaldoAnt", "ImpPagado", "ImpSaldoInsoluto"):
        checks.append(amount_check(key, ref[key], get(answer, key), "0.01"))
    _tax_lines(checks, "TrasladosDR", ref["TrasladosDR"], get(answer, "TrasladosDR"), "BaseDR", "ImporteDR",
               "0.000002", "limits")
    _tax_lines(checks, "TrasladosP", ref["TrasladosP"], get(answer, "TrasladosP"), "BaseP", "ImporteP",
               "0.0001", "0.0001")
    _totales(checks, ref["Totales"], get(answer, "Totales"))
    return Grade("T5", tuple(checks))


# --------------------------------------------------------------------------- T6
_T6_ALIASES = {doc["key"].upper(): S.synthetic_uuid(doc["label"]) for doc in S.T6_EXISTING}


def _resolve_model_ref(value: object, step_ids: list[str]) -> object:
    if not isinstance(value, str):
        return ("raw", show(value))
    text = value.strip()
    for index, step_id in enumerate(step_ids):
        if text.casefold() == step_id.casefold():
            return ("step", index)
    upper = text.upper()
    if upper in _T6_ALIASES:
        return ("uuid", _T6_ALIASES[upper])
    if upper in _T6_ALIASES.values():
        return ("uuid", upper)
    return ("raw", text)


def _resolve_ref_ref(value: str, ref_ids: list[str]) -> tuple:
    return ("step", ref_ids.index(value)) if value in ref_ids else ("uuid", value.upper())


def _ref_check(path: str, expected: str | None, got: object, step_ids: list[str], ref_ids: list[str]) -> Check:
    if expected is None:
        ok = got is MISSING or _null_like(got)
        return Check(path, "null", show(got), ok)
    ok = _resolve_model_ref(got, step_ids) == _resolve_ref_ref(expected, ref_ids)
    return Check(path, expected, show(got), ok)


def _refs_check(path: str, expected: list[str], got: object, step_ids: list[str], ref_ids: list[str]) -> Check:
    want = {_resolve_ref_ref(v, ref_ids) for v in expected}
    if got is MISSING or got is None:
        have: set = set()
    elif isinstance(got, list):
        have = {_resolve_model_ref(v, step_ids) for v in got if not _null_like(v)}
    elif _null_like(got):
        have = set()
    else:
        have = {("raw", show(got))}
    return Check(path, show(expected), show(got), want == have)


def _null_like(value: object) -> bool:
    return value is None or (isinstance(value, str) and value.strip().lower() in ("", "null", "none"))


def grade_t6(answer: dict, ref: dict) -> Grade:
    checks: list[Check] = []
    for sit in ref["situations"]:
        got_sit = find_by(get(answer, "situations"), "id", sit["id"], normalize=lambda v: int(v))
        got_steps = get(got_sit, "steps")
        candidates = [sit["steps"], *sit.get("alternatives", [])]  # alternative valid procedures, if any
        checks.extend(best_match([_t6_steps(sit["id"], ref_steps, got_steps) for ref_steps in candidates]))
    return Grade("T6", tuple(checks))


def _t6_steps(sit_id: int, ref_steps: list[dict], got_steps: object) -> list[Check]:
    checks: list[Check] = []
    steps_list = got_steps if isinstance(got_steps, list) else []
    step_ids = [str(s.get("step", "")) if isinstance(s, dict) else "" for s in steps_list]
    ref_ids = [s["step"] for s in ref_steps]
    checks.append(count_check(f"S{sit_id}.step_count", len(ref_steps), got_steps))
    for index, exp in enumerate(ref_steps):
        got = steps_list[index] if index < len(steps_list) else MISSING
        base = f"S{sit_id}.step{index + 1}"
        for key in exp["graded"]:
            if key == "Relacionados":
                checks.append(_refs_check(f"{base}.Relacionados", exp["Relacionados"], get(got, key), step_ids, ref_ids))
            elif key in ("UUID", "FolioSustitucion"):
                checks.append(_ref_check(f"{base}.{key}", exp[key], get(got, key), step_ids, ref_ids))
            elif key.startswith("Concepto."):
                sub = key.split(".", 1)[1]
                value = get(get(got, "Concepto"), sub)
                expected = exp["Concepto"][sub]
                if sub == "Descripcion":
                    checks.append(text_check(f"{base}.{key}", expected, value))
                elif sub == "Cantidad":
                    checks.append(amount_check(f"{base}.{key}", expected, value, "0"))
                else:
                    checks.append(code_check(f"{base}.{key}", expected, value))
            else:
                checks.append(code_check(f"{base}.{key}", exp[key], get(got, key)))
    return checks


# --------------------------------------------------------------------------- T7
def grade_t7(answer: dict, ref: dict) -> Grade:
    checks: list[Check] = []
    got_tot = get(answer, "totales")
    for key, value in ref["totales"].items():
        checks.append(amount_check(f"totales.{key}", value, get(got_tot, key), "0.01"))
    for line in ref["por_cfdi"]:
        got = find_by(get(answer, "por_cfdi"), "id", line["id"], normalize=lambda v: str(v).strip().upper())
        checks.append(amount_check(f"por_cfdi.{line['id']}", line["iva"], get(got, "iva"), "0.01", required=False))
    return Grade("T7", tuple(checks))


# --------------------------------------------------------------------------- T9
def _factor_key(value: object) -> object:
    return str(value).strip().casefold() if value is not None else None


def _rate_key(value: object) -> object:
    if value is None or value is MISSING or (isinstance(value, str) and value.strip().lower() in ("", "null", "none")):
        return None
    return to_decimal(value)


def _find_line(lines: object, prefix: str, impuesto: str, factor: str, rate: object) -> object:
    """Tax line matched by impuesto, factor and rate (rate absent for Exento)."""
    if not isinstance(lines, list):
        return MISSING
    for line in lines:
        if not isinstance(line, dict):
            continue
        try:
            if (str(line.get(f"Impuesto{prefix}", "")).strip() == impuesto
                    and _factor_key(line.get(f"TipoFactor{prefix}")) == _factor_key(factor)
                    and _rate_key(line.get(f"TasaOCuota{prefix}")) == _rate_key(rate)):
                return line
        except (ValueError, ArithmeticError):
            continue
    return MISSING


def _t9_lines(checks: list[Check], node: str, prefix: str, exp_lines: list[dict], got_lines: object,
              base_tol: str, importe_mode: str) -> None:
    checks.append(count_check(f"{node}.line_count", len(exp_lines), got_lines))
    base_key, imp_key = f"Base{prefix}", f"Importe{prefix}"
    for exp in exp_lines:
        rate = exp[f"TasaOCuota{prefix}"]
        got = _find_line(got_lines, prefix, exp[f"Impuesto{prefix}"], exp[f"TipoFactor{prefix}"], rate)
        label = f"{node}[{exp[f'Impuesto{prefix}']} {exp[f'TipoFactor{prefix}']} {rate or ''}]".replace(" ]", "]")
        checks.append(Check(f"{label}.present", "line present", "present" if got is not MISSING else "<missing>",
                            got is not MISSING))
        checks.append(amount_check(f"{label}.{base_key}", exp[base_key], get(got, base_key), base_tol))
        if rate is None:  # Exento: TasaOCuota and Importe must not exist
            checks.append(code_check(f"{label}.TasaOCuota{prefix}", None, get(got, f"TasaOCuota{prefix}")))
            checks.append(code_check(f"{label}.{imp_key}", None, get(got, imp_key)))
        elif importe_mode == "limits":
            lower, upper = importe_limits(to_decimal(exp[base_key]), to_decimal(rate))
            checks.append(range_check(f"{label}.{imp_key}", lower, upper, get(got, imp_key)))
        else:
            checks.append(amount_check(f"{label}.{imp_key}", exp[imp_key], get(got, imp_key), importe_mode))


def _t9_retenciones_p(checks: list[Check], exp_lines: list[dict], got_lines: object) -> None:
    checks.append(count_check("RetencionesP.line_count", len(exp_lines), got_lines))
    for exp in exp_lines:
        got = find_by(got_lines, "ImpuestoP", exp["ImpuestoP"], normalize=lambda v: str(v).strip())
        checks.append(amount_check(f"RetencionesP[{exp['ImpuestoP']}].ImporteP", exp["ImporteP"],
                                   get(got, "ImporteP"), "0.0001"))
        for key in ("BaseP", "TipoFactorP", "TasaOCuotaP"):  # RetencionP has ImpuestoP and ImporteP only (PG p.50)
            checks.append(code_check(f"RetencionesP[{exp['ImpuestoP']}].{key}", None, get(got, key)))


_T9_IVA_BASES = ("TotalTrasladosBaseIVA16", "TotalTrasladosBaseIVA8", "TotalTrasladosBaseIVA0",
                 "TotalTrasladosBaseIVAExento")
_T9_RET_TOTALS = ("TotalRetencionesIVA", "TotalRetencionesISR", "TotalRetencionesIEPS")


def _t9_totales(checks: list[Check], exp: dict, got: object) -> None:
    """Every Totales field except MontoTotalPagos is optional ("se puede registrar"), but with IVA traslados at
    least one IVA base total must exist (PG p.49) and with withholdings at least one withholding total (PG p.50).
    A field that is given must be correct."""
    for key, value in exp.items():
        given = get(got, key)
        if key != "MontoTotalPagos" and (given is MISSING or given is None):
            continue
        checks.append(amount_check(f"Totales.{key}", value, given, "0.01"))
    for name, group in (("iva_base_total_present", _T9_IVA_BASES), ("retention_total_present", _T9_RET_TOTALS)):
        present = [k for k in group if get(got, k) not in (MISSING, None)]
        checks.append(Check(f"Totales.{name}", "at least one of " + ", ".join(k for k in group if k in exp),
                            show(present), bool(present)))


def _t9_checks(answer: dict, ref: dict) -> list[Check]:
    checks: list[Check] = []
    exp_pago, got_pago = ref["Pago"], get(answer, "Pago")
    for key in ("FormaDePagoP", "MonedaP"):
        checks.append(code_check(f"Pago.{key}", exp_pago[key], get(got_pago, key)))
    for key in ("TipoCambioP", "Monto"):
        checks.append(amount_check(f"Pago.{key}", exp_pago[key], get(got_pago, key), "0"))
    got_docs = get(got_pago, "DoctoRelacionado")
    checks.append(count_check("DoctoRelacionado.line_count", len(exp_pago["DoctoRelacionado"]), got_docs))
    for exp in exp_pago["DoctoRelacionado"]:
        folio = exp["folio"]
        got = find_by(got_docs, "folio", folio, normalize=_folio_key)
        for key in ("MonedaDR", "ObjetoImpDR"):
            checks.append(code_check(f"{folio}.{key}", exp[key], get(got, key)))
        checks.append(amount_check(f"{folio}.EquivalenciaDR", exp["EquivalenciaDR"], get(got, "EquivalenciaDR"),
                                   "0.0000000001"))
        checks.append(int_check(f"{folio}.NumParcialidad", exp["NumParcialidad"], get(got, "NumParcialidad")))
        for key in ("ImpSaldoAnt", "ImpPagado", "ImpSaldoInsoluto"):
            checks.append(amount_check(f"{folio}.{key}", exp[key], get(got, key), "0.01"))
        _t9_lines(checks, f"{folio}.TrasladosDR", "DR", exp["TrasladosDR"], get(got, "TrasladosDR"), "0.000002", "limits")
        _t9_lines(checks, f"{folio}.RetencionesDR", "DR", exp["RetencionesDR"], get(got, "RetencionesDR"), "0.000002",
                  "limits")
    _t9_lines(checks, "TrasladosP", "P", exp_pago["TrasladosP"], get(got_pago, "TrasladosP"), "0.0001", "0.0001")
    _t9_retenciones_p(checks, exp_pago["RetencionesP"], get(got_pago, "RetencionesP"))
    _t9_totales(checks, ref["Totales"], get(answer, "Totales"))
    return checks


def grade_t9(answer: dict, ref: dict) -> Grade:
    """Graded against the reference, and, when the model's ImpPagado for the "rest" invoice is another value
    inside SAT's cross-currency limits (PG pp.31-32), against the answer recomputed from that value."""
    from cfdi_eval.solver import solve_t9

    candidates = [_t9_checks(answer, ref)]
    valid = ref.get("ImpPagado_valid_range")
    if valid:
        got = find_by(get(get(answer, "Pago"), "DoctoRelacionado"), "folio", valid["folio"], normalize=_folio_key)
        try:
            value = to_decimal(get(got, "ImpPagado")).quantize(to_decimal("0.01"))
        except (ValueError, ArithmeticError):
            value = None
        if value is not None and to_decimal(valid["min"]) <= value <= to_decimal(valid["max"]):
            key = next(inv["key"] for inv in S.T9_INVOICES if _folio_key(f"{inv['Serie']}-{inv['Folio']}")
                       == _folio_key(valid["folio"]))
            candidates.append(_t9_checks(answer, solve_t9({key: value})))
    return Grade("T9", tuple(best_match(candidates)))


# The top-level field that identifies each task's answer object in a response.
ANSWER_KEYS = {"T1": "receptores", "T2": "drafts", "T3": "payments", "T4": "documentos", "T5": "EquivalenciaDR",
               "T6": "situations", "T7": "totales", "T8": "cfdis", "T9": "Pago", "T10": "requests",
               "T11": "situations", "T12": "empleados"}

from .frontier import grade_t8, grade_t10, grade_t11, grade_t12  # noqa: E402

GRADERS = {"T1": grade_t1, "T2": grade_t2, "T3": grade_t3, "T4": grade_t4, "T5": grade_t5, "T6": grade_t6,
           "T7": grade_t7, "T8": grade_t8, "T9": grade_t9, "T10": grade_t10, "T11": grade_t11, "T12": grade_t12}


def grade(task: str, answer_text: str, ref: dict) -> Grade:
    """Grade a raw model response. A response without a parsable JSON object scores 0 and fails."""
    try:
        answer = parse_answer(answer_text, ANSWER_KEYS[task])
    except ValueError as exc:
        return Grade(task, (), parse_error=str(exc))
    return GRADERS[task](answer, ref)

