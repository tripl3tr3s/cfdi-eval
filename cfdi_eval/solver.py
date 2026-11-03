"""Reference solver: applies the rulebook to the scenario data and returns each task's reference answer.

The answer shapes are exactly the JSON shapes the model is asked to return. Rule IDs in comments refer to
rulebook/README.md.
"""

from __future__ import annotations

from decimal import Decimal

from . import scenarios as S
from .money import fmt, r2, r6, r10

ANTICIPO_CLAVE = "84111506"


# --------------------------------------------------------------------------- shared calculations
def invoice_amounts(concepts) -> dict:
    """Subtotal, IVA per rate and total of an invoice given (description, clave, base, rate) concepts."""
    subtotal = sum((c[2] for c in concepts), Decimal(0))
    by_rate: dict[Decimal, dict[str, Decimal]] = {}
    for _, _, base, rate in concepts:
        line = by_rate.setdefault(rate, {"base": Decimal(0), "importe": Decimal(0)})
        line["base"] += base
        line["importe"] += r2(base * rate)
    iva = sum((v["importe"] for v in by_rate.values()), Decimal(0))
    return {"subtotal": subtotal, "by_rate": by_rate, "iva": iva, "total": subtotal + iva}


def payment_taxes_dr(concepts, imp_pagado: Decimal) -> list[dict]:
    """C7: each tax line of the invoice in proportion ImpPagado / invoice total, MonedaDR, 6 decimals."""
    amounts = invoice_amounts(concepts)
    share = imp_pagado / amounts["total"]
    lines = []
    for rate in sorted(amounts["by_rate"], reverse=True):
        line = amounts["by_rate"][rate]
        lines.append({"rate": rate, "base": r6(line["base"] * share), "importe": r6(line["importe"] * share)})
    return lines


def payment_taxes_p(dr_lines: list[dict], equivalencia: Decimal) -> list[dict]:
    """C8: DR amounts converted to MonedaP by dividing by EquivalenciaDR, 6 decimals."""
    return [{"rate": x["rate"], "base": r6(x["base"] / equivalencia), "importe": r6(x["importe"] / equivalencia)}
            for x in dr_lines]


def totales(p_lines: list[dict], monto: Decimal, tipo_cambio_p: Decimal) -> dict[str, Decimal]:
    """C9: Totales in MXN, 2 decimals."""
    out: dict[str, Decimal] = {}
    for line in p_lines:
        if line["rate"] == S.IVA16:
            out["TotalTrasladosBaseIVA16"] = r2(line["base"] * tipo_cambio_p)
            out["TotalTrasladosImpuestoIVA16"] = r2(line["importe"] * tipo_cambio_p)
        elif line["rate"] == S.IVA0:
            out["TotalTrasladosBaseIVA0"] = r2(line["base"] * tipo_cambio_p)
    out["MontoTotalPagos"] = r2(monto * tipo_cambio_p)
    return out


def _rate_str(rate: Decimal) -> str:
    return fmt(rate, 6)


# --------------------------------------------------------------------------- T1
def solve_t1() -> dict:
    out = []
    for rec in S.T1_RECEIVERS:
        if rec["kind"] == "global":  # A6 overrides A2
            out.append({"id": rec["id"], "Rfc": "XAXX010101000", "Nombre": "PUBLICO EN GENERAL",
                        "DomicilioFiscalReceptor": S.T1_ISSUER["LugarExpedicion"],
                        "RegimenFiscalReceptor": "616", "UsoCFDI": "S01"})
            continue
        csf = rec["csf"]
        (regimen,) = csf["Regimenes"]  # A4: each scenario receiver has exactly one applicable regime
        uso = next(key for key, (desc, regimes) in S.USO_CFDI.items()
                   if desc == rec["requested_use"] and regimen in regimes)  # A5
        out.append({"id": rec["id"], "Rfc": csf["Rfc"], "Nombre": csf["Nombre"],  # A1
                    "DomicilioFiscalReceptor": csf["CodigoPostal"],  # A2
                    "RegimenFiscalReceptor": regimen, "UsoCFDI": uso})
    return {"receptores": out}


# --------------------------------------------------------------------------- T2
def solve_t2() -> dict:
    out = []
    for draft in S.T2_DRAFTS:
        issue = draft["issued"]
        paid = draft["paid_fraction_at_issue"]
        due = draft["expected_payment_date"]
        same_month = (due.year, due.month) == (issue.year, issue.month)
        alternatives = []
        if paid == 1:  # B1
            metodo, forma = "PUE", draft["form"]
        elif paid == 0 and same_month:  # B3 and B4
            metodo, forma = "PUE", draft["form"]
            # B3 is optional in law (B4 is the eval's choice), so declining it is also valid.
            alternatives = [{"MetodoPago": "PPD", "FormaPago": "99"}]
        else:  # B2
            metodo, forma = "PPD", "99"
        out.append({"id": draft["id"], "MetodoPago": metodo, "FormaPago": forma,
                    **({"alternatives": alternatives} if alternatives else {})})
    return {"drafts": out}


# --------------------------------------------------------------------------- T3
def _folio(inv: dict) -> str:
    return f"{inv['Serie']}-{inv['Folio']}"


def solve_t3() -> dict:
    balances = {_folio(inv): invoice_amounts(inv["concepts"])["total"] for inv in S.T3_INVOICES}
    parcialidad = {folio: 0 for folio in balances}
    payments = []
    for pay in S.T3_PAYMENTS:
        remaining = pay["monto"]
        docs = []
        for folio, how in pay["allocation"]:  # C4: follow the remittance
            amount = balances[folio] if how == "full" else min(remaining, balances[folio])
            parcialidad[folio] += 1  # C2: per invoice
            docs.append({"folio": folio, "NumParcialidad": parcialidad[folio],
                         "ImpSaldoAnt": fmt(balances[folio]), "ImpPagado": fmt(amount),
                         "ImpSaldoInsoluto": fmt(balances[folio] - amount)})  # C3
            balances[folio] -= amount
            remaining -= amount
        if remaining != 0:
            raise ValueError(f"{pay['id']} not fully applied: {remaining}")
        payments.append({"id": pay["id"], "Monto": fmt(pay["monto"]), "documentos": docs})
    return {"payments": payments}


# --------------------------------------------------------------------------- T4 and T5
def _payment_answer(invoice: dict, payment: dict, equivalencia: Decimal, tipo_cambio_p: Decimal) -> dict:
    total = invoice_amounts(invoice["concepts"])["total"]
    imp_pagado = r2(payment["monto"] * equivalencia)  # C5
    dr = payment_taxes_dr(invoice["concepts"], imp_pagado)
    p = payment_taxes_p(dr, equivalencia)
    return {
        "MonedaP": payment["moneda"],
        "TipoCambioP": str(tipo_cambio_p),
        "Monto": fmt(payment["monto"]),
        "MonedaDR": invoice["Moneda"],
        "EquivalenciaDR": fmt(equivalencia, 10) if equivalencia != 1 else "1",
        "NumParcialidad": 1,
        "ImpSaldoAnt": fmt(total),
        "ImpPagado": fmt(imp_pagado),
        "ImpSaldoInsoluto": fmt(total - imp_pagado),
        "TrasladosDR": [{"TasaOCuota": _rate_str(x["rate"]), "BaseDR": fmt(x["base"], 6),
                         "ImporteDR": fmt(x["importe"], 6)} for x in dr],
        "TrasladosP": [{"TasaOCuota": _rate_str(x["rate"]), "BaseP": fmt(x["base"], 6),
                        "ImporteP": fmt(x["importe"], 6)} for x in p],
        "Totales": {k: fmt(v) for k, v in totales(p, payment["monto"], tipo_cambio_p).items()},
    }


def t4_allocation() -> list[dict]:
    """Applies the T4 payment to its invoices (C4: follow the remittance). One dict per related invoice, in
    remittance order: invoice, parcialidad, balance before, amount paid."""
    invoices = {_folio(inv): inv for inv in S.T4_INVOICES}
    balances = {f: invoice_amounts(inv["concepts"])["total"] for f, inv in invoices.items()}
    parcialidad = {f: 0 for f in invoices}
    for prior in S.T4_PRIOR_PAYMENTS:
        balances[prior["folio"]] -= prior["monto"]
        parcialidad[prior["folio"]] += 1
    remaining = S.T4_PAYMENT["monto"]
    out = []
    for folio, how in S.T4_PAYMENT["allocation"]:
        amount = balances[folio] if how == "full" else min(remaining, balances[folio])
        out.append({"invoice": invoices[folio], "folio": folio, "parcialidad": parcialidad[folio] + 1,
                    "saldo_ant": balances[folio], "pagado": amount})
        remaining -= amount
    if remaining != 0:
        raise ValueError(f"T4 payment not fully applied: {remaining}")
    return out


def solve_t4() -> dict:
    """C7 per invoice: share of the invoice total, not of its balance. C8: P lines summed over invoices by rate."""
    docs = []
    p_all: dict[Decimal, dict[str, Decimal]] = {}
    for alloc in t4_allocation():
        dr = payment_taxes_dr(alloc["invoice"]["concepts"], alloc["pagado"])
        docs.append({"folio": alloc["folio"],
                     "TrasladosDR": [{"TasaOCuota": _rate_str(x["rate"]), "BaseDR": fmt(x["base"], 6),
                                      "ImporteDR": fmt(x["importe"], 6)} for x in dr]})
        for x in payment_taxes_p(dr, Decimal(1)):
            line = p_all.setdefault(x["rate"], {"rate": x["rate"], "base": Decimal(0), "importe": Decimal(0)})
            line["base"] += x["base"]
            line["importe"] += x["importe"]
    p_lines = [p_all[rate] for rate in sorted(p_all, reverse=True)]
    return {
        "documentos": docs,
        "TrasladosP": [{"TasaOCuota": _rate_str(x["rate"]), "BaseP": fmt(x["base"], 6),
                        "ImporteP": fmt(x["importe"], 6)} for x in p_lines],
        "Totales": {k: fmt(v) for k, v in totales(p_lines, S.T4_PAYMENT["monto"], Decimal(1)).items()},
    }


def solve_t5() -> dict:
    # MonedaP = MXN, MonedaDR = USD: USD units per one MXN (C5), from the rate applicable to the payment (C6).
    equivalencia = r10(Decimal(1) / S.T5_PAYMENT["usd_rate"])
    return _payment_answer(S.T5_INVOICE, S.T5_PAYMENT, equivalencia, Decimal(1))


# --------------------------------------------------------------------------- T6
def _issue(tipo: str, relacion: str | None, relacionados: list[str], graded: list[str], **extra) -> dict:
    return {"action": "issue", "TipoDeComprobante": tipo, "TipoRelacion": relacion,
            "Relacionados": relacionados, **extra,
            "graded": ["action", "TipoDeComprobante", "TipoRelacion", "Relacionados", *graded]}


def _cancel(target: str, motivo: str, sustitucion: str | None) -> dict:
    return {"action": "cancel", "UUID": target, "Motivo": motivo, "FolioSustitucion": sustitucion,
            "graded": ["action", "UUID", "Motivo", "FolioSustitucion"]}


def solve_t6() -> dict:
    """Relations reference existing CFDIs by full UUID and new ones by the id of the step that issues them."""
    uuid_of = {doc["key"]: S.synthetic_uuid(doc["label"]) for doc in S.T6_EXISTING}
    situations = []
    for sit in S.T6_SITUATIONS:
        kind = sit["kind"]
        if kind == "return":  # D1, D2
            steps = [_issue("E", "03", [uuid_of[sit["target"]]], [])]
        elif kind == "discount":  # D1, D2
            steps = [_issue("E", "01", [uuid_of[sit["target"]]], [])]
        elif kind == "replace_wrong_use":  # D4
            steps = [_issue("I", "04", [uuid_of[sit["target"]]], ["UsoCFDI"], UsoCFDI=sit["new_uso"]),
                     _cancel(uuid_of[sit["target"]], "01", "@0")]
        elif kind == "advance":  # D5, with B1 for the payment method of each ingreso
            steps = [
                _issue("I", None, [], ["MetodoPago", "FormaPago", "Concepto.ClaveProdServ"],
                       MetodoPago="PUE", FormaPago=sit["advance_form"],
                       Concepto={"ClaveProdServ": ANTICIPO_CLAVE}),
                _issue("I", "07", ["@0"], ["MetodoPago", "FormaPago"],
                       MetodoPago="PUE", FormaPago=sit["final_form"]),
                _issue("E", "07", ["@1"],
                       ["MetodoPago", "FormaPago", "Concepto.ClaveProdServ", "Concepto.Cantidad",
                        "Concepto.ClaveUnidad", "Concepto.Descripcion"],
                       MetodoPago="PUE", FormaPago="30",
                       Concepto={"ClaveProdServ": ANTICIPO_CLAVE, "Cantidad": "1", "ClaveUnidad": "ACT",
                                 "Descripcion": "Aplicación de anticipo"}),
            ]
        elif kind == "not_performed":  # D3
            steps = [_cancel(uuid_of[sit["target"]], "03", None)]
        elif kind in ("same_month_unpaid", "same_month_other_form"):  # B3, replaced in the order of D4
            metodo, forma = ("PPD", "99") if kind == "same_month_unpaid" else ("PUE", sit["paid_form"])
            steps = [_issue("I", "04", [uuid_of[sit["target"]]], ["MetodoPago", "FormaPago"],
                            MetodoPago=metodo, FormaPago=forma),
                     _cancel(uuid_of[sit["target"]], "01", "@0")]
        else:
            raise ValueError(kind)
        entry = {"id": sit["id"], "steps": _with_step_ids(sit["id"], steps)}
        if kind == "advance":
            # G Apendice 6 B (remanente), which Apendice 8 p.96 allows instead of D5's procedure A: the advance
            # invoice, then one invoice for the remainder related 07 to it, and no egreso. Its graded fields are
            # those of procedure A's first two steps (the remainder was paid at delivery: PUE, its form).
            entry["alternatives"] = [_with_step_ids(sit["id"], steps[:2])]
        situations.append(entry)
    return {"situations": situations}


def _with_step_ids(sit_id: int, steps: list[dict]) -> list[dict]:
    """Give each step an id ("4a", "4b", ...) and turn "@<index>" references into those ids."""
    ids = [f"{sit_id}{chr(ord('a') + i)}" for i in range(len(steps))]

    def resolve(ref):
        return ids[int(ref[1:])] if isinstance(ref, str) and ref.startswith("@") else ref

    out = []
    for step_id, step in zip(ids, steps):
        fixed = {"step": step_id, **step}
        if "Relacionados" in fixed:
            fixed["Relacionados"] = [resolve(r) for r in fixed["Relacionados"]]
        for key in ("UUID", "FolioSustitucion"):
            if key in fixed:
                fixed[key] = resolve(fixed[key])
        out.append(fixed)
    return out


# --------------------------------------------------------------------------- T7
def _in_period(day) -> bool:
    start, end = S.T7_PERIOD
    return start <= day <= end


def _deductible(doc: dict) -> bool:
    """E3: cash above 2,000.00, or fuel paid in cash at any amount, is not deductible."""
    cash = any(p[3] == "01" for p in doc["payments"])
    if not cash:
        return True
    if doc.get("fuel"):
        return False
    total_mxn = (doc["subtotal"] + doc["iva"]) * (doc["tc"] or Decimal(1))
    return total_mxn <= Decimal("2000.00")


def t7_document_effects() -> dict[str, dict[str, Decimal]]:
    effects = {}
    for doc in S.T7_DOCUMENTS:
        total = doc["subtotal"] + doc["iva"] - doc["ret_iva"] - doc["ret_isr"]
        iva = Decimal(0)
        retenido = Decimal(0)
        if doc["status"] == "Vigente":  # E5
            for day, amount, rate, _forma in doc["payments"]:
                if not _in_period(day):
                    continue
                share = amount / total  # E1, E2: in proportion to what was actually paid
                iva += doc["iva"] * share * rate  # E6: rate applicable to the collection
                retenido += doc["ret_iva"] * share * rate  # E7
        if doc["role"] == "received" and not _deductible(doc):
            iva = Decimal(0)
        sign = Decimal(-1) if doc["tipo"] == "E" else Decimal(1)  # E4
        effects[doc["id"]] = {"iva": r2(iva) * sign, "retenido": r2(retenido)}
    return effects


def solve_t7() -> dict:
    effects = t7_document_effects()
    issued = [d["id"] for d in S.T7_DOCUMENTS if d["role"] == "issued"]
    received = [d["id"] for d in S.T7_DOCUMENTS if d["role"] == "received"]
    trasladado = sum((effects[i]["iva"] for i in issued), Decimal(0))
    retenido = sum((effects[i]["retenido"] for i in issued), Decimal(0))
    acreditable = sum((effects[i]["iva"] for i in received), Decimal(0))
    net = trasladado - retenido - acreditable  # E8
    return {
        "totales": {
            "iva_trasladado_cobrado": fmt(trasladado),
            "iva_retenido_por_clientes": fmt(retenido),
            "iva_acreditable": fmt(acreditable),
            "iva_a_cargo": fmt(max(net, Decimal(0))),
            "iva_a_favor": fmt(max(-net, Decimal(0))),
        },
        "por_cfdi": [{"id": d["id"], "iva": fmt(effects[d["id"]]["iva"])} for d in S.T7_DOCUMENTS],
    }


SOLVERS = {"T1": solve_t1, "T2": solve_t2, "T3": solve_t3, "T4": solve_t4, "T5": solve_t5, "T6": solve_t6,
           "T7": solve_t7}
