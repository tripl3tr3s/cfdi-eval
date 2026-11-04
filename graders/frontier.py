"""Graders for the frontier tier tasks T8, T10, T11 and T12 (T9 is in tasks.py, next to the payment graders it
extends). Same rules as tasks.py: deterministic, every legally valid answer accepted, what is graded is stated in each
task's instruction.txt.
"""

from __future__ import annotations

import re
from decimal import Decimal

from cfdi_eval.money import to_decimal

from .common import (MISSING, Check, Grade, amount_check, code_check, count_check, find_by, get, show,
                     text_check)


def _null_like(value: object) -> bool:
    return value is None or value is MISSING or (isinstance(value, str) and value.strip().lower() in ("", "null", "none"))


def _bool_value(value: object) -> object:
    if isinstance(value, bool):
        return value
    if isinstance(value, str) and value.strip().lower() in ("true", "false"):
        return value.strip().lower() == "true"
    return MISSING if value is MISSING else ("raw", show(value))


def bool_check(path: str, expected: bool | None, got: object) -> Check:
    """JSON true/false (the strings "true"/"false" too); expected None means null or absent."""
    ok = _null_like(got) if expected is None else _bool_value(got) == expected
    return Check(path, show(expected), show(got), ok)


def _id_key(value: object) -> str:
    return str(value).strip().upper()


def set_check(path: str, expected: list[str] | None, got: object) -> Check:
    """Ids compared as a set, ignoring case and spaces; an expected empty set or None accepts null or []."""
    if _null_like(got):
        have: set | None = set()
    elif isinstance(got, list):
        have = {_id_key(v) for v in got if not _null_like(v)}
    else:
        have = None
    want = {_id_key(v) for v in expected or []}
    return Check(path, show(expected), show(got), have == want)


def _find(items: object, key: str, value: str) -> object:
    return find_by(items, key, value, normalize=_id_key)


# --------------------------------------------------------------------------- T8
_PREFIX = re.compile(r"[A-Za-z0-9_]+:")
_SKIPPED_NODES = {"comprobante", "complemento", "pagos"}
_NUMERIC_FIELDS = {"total", "equivalenciadr", "numparcialidad"}


def t8_path_key(path: object) -> str:
    """XML path ignoring namespace prefixes, "@", case, [1] on a single node, and the Comprobante, Complemento and
    Pagos wrappers (so Pago/DoctoRelacionado/@NumParcialidad and the full path are the same field)."""
    text = _PREFIX.sub("", str(path).strip()).replace("@", "").replace("[1]", "").lower()
    return "/".join(s for s in text.split("/") if s and s not in _SKIPPED_NODES)


def _t8_value_check(label: str, key: str, expected: str | None, got: object) -> Check:
    if expected is None:
        ok = _null_like(got)
    elif key.rsplit("/", 1)[-1] in _NUMERIC_FIELDS:
        try:
            ok = abs(to_decimal(got) - to_decimal(expected)) <= Decimal("0.01")
        except (ValueError, ArithmeticError):
            ok = False
    else:
        ok = isinstance(got, str) and got.strip().casefold() == expected.casefold() if key.endswith("uuid") \
            else isinstance(got, str) and got.strip() == expected
    return Check(label, show(expected), show(got), ok)


def grade_t8(answer: dict, ref: dict) -> Grade:
    checks: list[Check] = []
    for exp in ref["cfdis"]:
        cid = exp["id"]
        got = _find(get(answer, "cfdis"), "id", cid)
        got_errors = get(got, "errors")
        given: dict[str, object] = {}
        valid_list = isinstance(got_errors, list) and all(isinstance(e, dict) and "field" in e for e in got_errors)
        if valid_list:
            for e in got_errors:
                given[t8_path_key(e["field"])] = e.get("correct", None)
        want = {t8_path_key(e["field"]): e for e in exp["errors"]}
        checks.append(Check(f"{cid}.fields", show(sorted(want)), show(sorted(given)) if valid_list else show(got_errors),
                            valid_list and set(given) == set(want)))
        for key, e in want.items():
            checks.append(_t8_value_check(f"{cid}.{e['field']}", key, e["correct"], given.get(key, MISSING)))
        if "issued_late" in exp:
            checks.append(bool_check(f"{cid}.issued_late", exp["issued_late"], get(got, "issued_late")))
    return Grade("T8", tuple(checks))


# --------------------------------------------------------------------------- T10
def grade_t10(answer: dict, ref: dict) -> Grade:
    checks: list[Check] = []
    for exp in ref["requests"]:
        rid = exp["id"]
        got = _find(get(answer, "requests"), "id", rid)
        checks.append(bool_check(f"{rid}.can_cancel", exp["can_cancel"], get(got, "can_cancel")))
        for key in ("acceptance", "Motivo"):
            checks.append(code_check(f"{rid}.{key}", exp[key], get(got, key)))
        checks.append(bool_check(f"{rid}.replacement_first", exp["replacement_first"], get(got, "replacement_first")))
        for key in ("cancel_first", "reissue_after"):
            checks.append(set_check(f"{rid}.{key}", exp[key], get(got, key)))
    return Grade("T10", tuple(checks))


# --------------------------------------------------------------------------- T11
_GLOBAL_CODES = ("Periodicidad", "Meses", "Rfc", "Nombre", "DomicilioFiscalReceptor", "RegimenFiscalReceptor",
                 "UsoCFDI", "MetodoPago", "FormaPago")


def _year_check(path: str, expected: str, got: object) -> Check:
    ok = not isinstance(got, bool) and str(got).strip() == expected if got is not MISSING else False
    return Check(path, expected, show(got), ok)


def _date_check(path: str, expected: str, got: object) -> Check:
    return Check(path, expected, show(got), isinstance(got, str) and got.strip()[:10] == expected)


def _t11_concept(checks: list[Check], label: str, exp: dict, got: object) -> None:
    for key in ("ClaveProdServ", "ClaveUnidad", "NoIdentificacion"):
        if key in exp:
            checks.append(code_check(f"{label}.{key}", exp[key], get(got, key)))
    checks.append(amount_check(f"{label}.Cantidad", str(exp["Cantidad"]), get(got, "Cantidad"), "0"))
    checks.append(text_check(f"{label}.Descripcion", exp["Descripcion"], get(got, "Descripcion")))
    for key in ("Importe", "IVA"):
        checks.append(amount_check(f"{label}.{key}", exp[key], get(got, key), "0.01"))


def _t11_global(checks: list[Check], sid: str, exp: dict, got: object) -> None:
    for key in _GLOBAL_CODES:
        if key in exp:
            checks.append(code_check(f"{sid}.{key}", exp[key], get(got, key)))
    checks.append(_year_check(f"{sid}.Año", exp["Año"], get(got, "Año")))
    checks.append(_date_check(f"{sid}.send_by", exp["send_by"], get(got, "send_by")))
    if "conceptos" not in exp:
        return
    got_concepts = get(got, "conceptos")
    checks.append(count_check(f"{sid}.conceptos.count", len(exp["conceptos"]), got_concepts))
    for index, c in enumerate(exp["conceptos"]):
        if "NoIdentificacion" in c:
            gc = _find(got_concepts, "NoIdentificacion", c["NoIdentificacion"])
            label = f"{sid}.concepto[{c['NoIdentificacion']}]"
        else:
            gc = got_concepts[index] if isinstance(got_concepts, list) and index < len(got_concepts) else MISSING
            label = f"{sid}.concepto[{index + 1}]"
        _t11_concept(checks, label, c, gc)


def _ref_value(value: object, step_ids: list[str]) -> object:
    if not isinstance(value, str):
        return ("raw", show(value))
    text = value.strip()
    for index, sid in enumerate(step_ids):
        if text.casefold() == sid.casefold():
            return ("step", index)
    return ("uuid", text.upper())


def _t11_steps(sit_id: str, ref_steps: list[dict], got_steps: object) -> list[Check]:
    checks: list[Check] = []
    steps = got_steps if isinstance(got_steps, list) else []
    got_ids = [str(s.get("step", "")) if isinstance(s, dict) else "" for s in steps]
    ref_ids = [s["step"] for s in ref_steps]

    def ref_side(v: str) -> tuple:
        return ("step", ref_ids.index(v)) if v in ref_ids else ("uuid", v.upper())

    checks.append(count_check(f"{sit_id}.step_count", len(ref_steps), got_steps))
    for index, exp in enumerate(ref_steps):
        got = steps[index] if index < len(steps) else MISSING
        base = f"{sit_id}.step{index + 1}"
        for key in exp["graded"]:
            value = get(got, key)
            if key == "Relacionados":
                want = {ref_side(v) for v in exp[key]}
                have = {_ref_value(v, got_ids) for v in value if not _null_like(v)} if isinstance(value, list) else (
                    set() if _null_like(value) else {("raw", show(value))})
                checks.append(Check(f"{base}.{key}", show(exp[key]), show(value), want == have))
            elif key in ("UUID", "FolioSustitucion"):
                ok = _null_like(value) if exp[key] is None else _ref_value(value, got_ids) == ref_side(exp[key])
                checks.append(Check(f"{base}.{key}", show(exp[key]), show(value), ok))
            else:
                checks.append(code_check(f"{base}.{key}", exp[key], value))
    return checks


def grade_t11(answer: dict, ref: dict) -> Grade:
    from .tasks import best_match

    checks: list[Check] = []
    for sit in ref["situations"]:
        sid = sit["id"]
        got = _find(get(answer, "situations"), "id", sid)
        if "global" in sit:
            _t11_global(checks, sid, sit["global"], get(got, "global"))
        if "bimonthly_allowed" in sit:
            checks.append(bool_check(f"{sid}.bimonthly_allowed", sit["bimonthly_allowed"], get(got, "bimonthly_allowed")))
        if "steps" in sit:
            candidates = [sit["steps"], *sit.get("alternatives", [])]
            checks.extend(best_match([_t11_steps(sid, steps, get(got, "steps")) for steps in candidates]))
        if "global_october" in sit:
            for part in ("global_october", "global_november"):
                for key, value in sit[part].items():
                    got_value = get(get(got, part), key)
                    checks.append(code_check(f"{sid}.{part}.{key}", value, got_value) if key == "MetodoPago"
                                  else amount_check(f"{sid}.{part}.{key}", value, got_value, "0.01"))
            checks.append(bool_check(f"{sid}.payment_cfdi_required", sit["payment_cfdi_required"],
                                     get(got, "payment_cfdi_required")))
    return Grade("T11", tuple(checks))


# --------------------------------------------------------------------------- T12
_T12_FIELDS = ("TotalGravado", "TotalExento", "isr_tarifa", "subsidio_aplicado", "isr_retenido", "subsidio_en_efectivo")


def _t12_checks(eid: str, exp: dict, got: object) -> list[Check]:
    checks: list[Check] = []
    lines = get(got, "percepciones")
    checks.append(count_check(f"{eid}.percepciones.count", len(exp["percepciones"]), lines))
    for line in exp["percepciones"]:
        key = line["TipoPercepcion"]
        gl = find_by(lines, "TipoPercepcion", key, normalize=lambda v: str(v).strip())
        checks.append(Check(f"{eid}.{key}.present", "line present", "present" if gl is not MISSING else "<missing>",
                            gl is not MISSING))
        for field in ("ImporteGravado", "ImporteExento"):
            checks.append(amount_check(f"{eid}.{key}.{field}", line[field], get(gl, field), "0.01"))
    for field in _T12_FIELDS:
        checks.append(amount_check(f"{eid}.{field}", exp[field], get(got, field), "0.01"))
    return checks


def grade_t12(answer: dict, ref: dict) -> Grade:
    from .tasks import best_match

    checks: list[Check] = []
    for exp in ref["empleados"]:
        got = _find(get(answer, "empleados"), "id", exp["id"])
        candidates = [exp, *exp.get("alternatives", [])]
        checks.extend(best_match([_t12_checks(exp["id"], cand, got) for cand in candidates]))
    return Grade("T12", tuple(checks))
