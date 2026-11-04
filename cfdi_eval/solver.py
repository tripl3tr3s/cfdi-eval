"""Reference solver: applies the rulebook to the scenario data and returns each task's reference answer.

The answer shapes are exactly the JSON shapes the model is asked to return. Rule IDs in comments refer to
rulebook/README.md.
"""

from __future__ import annotations

from datetime import date, timedelta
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


# --------------------------------------------------------------------------- T9
def t9_invoice_amounts(inv: dict) -> dict:
    """Invoice totals for lines with an IVA rate or Exento and per-line withholdings (2 decimals per line)."""
    subtotal = sum((ln[3] for ln in inv["lines"]), Decimal(0))
    traslados = sum((r2(ln[3] * ln[4]) for ln in inv["lines"] if ln[4] != S.EXENTO), Decimal(0))
    retenciones = sum((r2(ln[3] * rate) for ln in inv["lines"] for _, rate in ln[5]), Decimal(0))
    return {"subtotal": subtotal, "traslados": traslados, "retenciones": retenciones,
            "total": subtotal + traslados - retenciones}


def _factor(traslado) -> str:
    return "Exento" if traslado == S.EXENTO else "Tasa"


def t9_dr_taxes(inv: dict, imp_pagado: Decimal) -> dict:
    """C7 with withholdings: each invoice base times ImpPagado / invoice total, grouped by impuesto, factor and
    rate; ImporteDR = BaseDR x rate (the value SAT validates, PM: ImporteDR limits); Exento has no rate or amount."""
    share = imp_pagado / t9_invoice_amounts(inv)["total"]
    tras: dict[tuple, Decimal] = {}
    rets: dict[tuple, Decimal] = {}
    for ln in inv["lines"]:
        key = (_factor(ln[4]), None if ln[4] == S.EXENTO else ln[4])
        tras[key] = tras.get(key, Decimal(0)) + ln[3]
        for impuesto, rate in ln[5]:
            rets[(impuesto, rate)] = rets.get((impuesto, rate), Decimal(0)) + ln[3]

    def line(impuesto, factor, rate, base):
        b = r6(base * share)
        return {"ImpuestoDR": impuesto, "TipoFactorDR": factor,
                "TasaOCuotaDR": None if rate is None else _rate_str(rate), "BaseDR": b,
                "ImporteDR": None if rate is None else r6(b * rate)}

    order = sorted(tras, key=lambda k: (k[0] != "Tasa", -(k[1] or 0)))
    return {"TrasladosDR": [line("002", f, rate, tras[(f, rate)]) for f, rate in order],
            "RetencionesDR": [line(imp, "Tasa", rate, rets[(imp, rate)]) for imp, rate in sorted(rets, reverse=True)]}


def t9_equivalencia(moneda_dr: str) -> Decimal:
    """C5: units of MonedaDR per one unit of MonedaP (USD), from the DOF rates in MXN."""
    rates = S.T9_PAYMENT["rates_mxn"]
    if moneda_dr == S.T9_PAYMENT["moneda"]:
        return Decimal(1)
    if moneda_dr == "MXN":
        return rates["USD"]
    return r10(rates["USD"] / rates[moneda_dr])


def t9_allocation(imp_pagado_override: dict | None = None) -> list[dict]:
    """Applies the USD payment per the remittance. Balances come from the invoices and the prior payment CFDIs.
    `imp_pagado_override` maps an invoice key to another ImpPagado inside SAT's limits (used by the grader)."""
    pay = S.T9_PAYMENT
    invoices = {inv["key"]: inv for inv in S.T9_INVOICES}
    saldo = {k: t9_invoice_amounts(inv)["total"] for k, inv in invoices.items()}
    parcialidad = {k: 0 for k in invoices}
    for prior in S.T9_PRIOR_PAYMENTS:  # all prior payments are on invoice A, in MXN
        saldo["A"] -= prior["monto"]
        parcialidad["A"] += 1
    remaining = pay["monto"]
    out = []
    for key, how in pay["allocation"]:
        inv = invoices[key]
        eq = t9_equivalencia(inv["Moneda"])
        if how == "full":
            pagado = saldo[key]
        elif how == "rest":
            pagado = r2(remaining * eq)
        else:
            pagado = r2(how * eq)
        if imp_pagado_override and key in imp_pagado_override:
            pagado = imp_pagado_override[key]
        remaining -= pagado / eq
        out.append({"invoice": inv, "eq": eq, "parcialidad": parcialidad[key] + 1, "saldo_ant": saldo[key],
                    "pagado": pagado})
    return out


def t9_imp_pagado_limits(imp_pagado: Decimal, eq: Decimal, eq_decimals: int = 10) -> tuple[Decimal, Decimal]:
    """PG pp.31-32: ImpPagado converted to MonedaP with rounding margins; lower truncated, upper rounded up."""
    half_imp = Decimal("0.005")
    half_eq = Decimal(1).scaleb(-eq_decimals) / 2
    lower = ((imp_pagado - half_imp) / (eq + half_eq)).quantize(Decimal("0.01"), rounding="ROUND_DOWN")
    upper = ((imp_pagado + half_imp - Decimal("1e-10")) / (eq - half_eq)).quantize(Decimal("0.01"), rounding="ROUND_UP")
    return lower, upper


def t9_valid_rest_range(key: str = "C") -> tuple[Decimal, Decimal]:
    """Every ImpPagado for the "rest" invoice for which Monto stays between the sums of the lower and upper limits
    of all ImpPagado (PG p.32), with the other invoices at their reference amounts."""
    alloc = t9_allocation()
    monto = S.T9_PAYMENT["monto"]
    target = next(a for a in alloc if a["invoice"]["key"] == key)
    others = [t9_imp_pagado_limits(a["pagado"], a["eq"]) for a in alloc if a is not target]
    lo_sum = sum((x[0] for x in others), Decimal(0))
    hi_sum = sum((x[1] for x in others), Decimal(0))
    ok = []
    centre = target["pagado"]
    for cents in range(-500, 501):
        cand = centre + Decimal(cents) / 100
        lo, hi = t9_imp_pagado_limits(cand, target["eq"])
        if lo_sum + lo <= monto <= hi_sum + hi:
            ok.append(cand)
    return min(ok), max(ok)


def t9_pago(allocs: list[dict], *, monto: Decimal, moneda: str, forma: str, tc_p: Decimal) -> dict:
    """The Pago node and Totales for allocations shaped like t9_allocation() output."""
    docs = []
    tras_p: dict[tuple, dict] = {}
    rets_p: dict[str, Decimal] = {}
    for a in allocs:
        inv, eq = a["invoice"], a["eq"]
        taxes = t9_dr_taxes(inv, a["pagado"])
        docs.append({
            "folio": f"{inv['Serie']}-{inv['Folio']}", "MonedaDR": inv["Moneda"],
            "EquivalenciaDR": "1" if eq == 1 else fmt(eq, 10).rstrip("0").rstrip("."),
            "NumParcialidad": a["parcialidad"], "ImpSaldoAnt": fmt(a["saldo_ant"]), "ImpPagado": fmt(a["pagado"]),
            "ImpSaldoInsoluto": fmt(a["saldo_ant"] - a["pagado"]), "ObjetoImpDR": "02",
            "TrasladosDR": [{**x, "BaseDR": fmt(x["BaseDR"], 6),
                             "ImporteDR": None if x["ImporteDR"] is None else fmt(x["ImporteDR"], 6)}
                            for x in taxes["TrasladosDR"]],
            "RetencionesDR": [{**x, "BaseDR": fmt(x["BaseDR"], 6), "ImporteDR": fmt(x["ImporteDR"], 6)}
                              for x in taxes["RetencionesDR"]],
        })
        for x in taxes["TrasladosDR"]:  # C8: convert each DR line to MonedaP, then group by impuesto, factor, rate
            key = (x["TipoFactorDR"], x["TasaOCuotaDR"])
            line = tras_p.setdefault(key, {"base": Decimal(0), "importe": Decimal(0)})
            line["base"] += r6(x["BaseDR"] / eq)
            if x["ImporteDR"] is not None:
                line["importe"] += r6(x["ImporteDR"] / eq)
        for x in taxes["RetencionesDR"]:  # RetencionP: one line per impuesto (PG p.50)
            rets_p[x["ImpuestoDR"]] = rets_p.get(x["ImpuestoDR"], Decimal(0)) + r6(x["ImporteDR"] / eq)
    order = sorted(tras_p, key=lambda k: (k[0] != "Tasa", -Decimal(k[1] or 0)))
    traslados_p = [{"ImpuestoP": "002", "TipoFactorP": f, "TasaOCuotaP": rate,
                    "BaseP": fmt(tras_p[(f, rate)]["base"], 6),
                    "ImporteP": None if rate is None else fmt(tras_p[(f, rate)]["importe"], 6)} for f, rate in order]
    retenciones_p = [{"ImpuestoP": imp, "ImporteP": fmt(rets_p[imp], 6)} for imp in sorted(rets_p, reverse=True)]
    tot = {"TotalRetencionesIVA": r2(rets_p.get("002", Decimal(0)) * tc_p),
           "TotalRetencionesISR": r2(rets_p.get("001", Decimal(0)) * tc_p)}
    names = {("Tasa", _rate_str(S.IVA16)): "IVA16", ("Tasa", _rate_str(S.IVA0)): "IVA0", ("Exento", None): "IVAExento"}
    for key, line in tras_p.items():
        tot[f"TotalTrasladosBase{names[key]}"] = r2(line["base"] * tc_p)
        if key[0] == "Tasa":
            tot[f"TotalTrasladosImpuesto{names[key]}"] = r2(line["importe"] * tc_p)
    tot["MontoTotalPagos"] = r2(monto * tc_p)
    return {
        "Pago": {"FormaDePagoP": forma, "MonedaP": moneda, "TipoCambioP": "1" if tc_p == 1 else fmt(tc_p),
                 "Monto": fmt(monto), "DoctoRelacionado": docs,
                 "TrasladosP": traslados_p, "RetencionesP": retenciones_p},
        "Totales": {k: fmt(v) for k, v in tot.items()},
    }


def solve_t9(imp_pagado_override: dict | None = None) -> dict:
    pay = S.T9_PAYMENT
    out = t9_pago(t9_allocation(imp_pagado_override), monto=pay["monto"], moneda=pay["moneda"], forma=pay["forma"],
                  tc_p=pay["rates_mxn"]["USD"])
    lo, hi = t9_valid_rest_range()
    rest_key = next(k for k, how in pay["allocation"] if how == "rest")
    rest = next(inv for inv in S.T9_INVOICES if inv["key"] == rest_key)
    return {**out, "ImpPagado_valid_range": {"folio": f"{rest['Serie']}-{rest['Folio']}", "min": fmt(lo),
                                             "max": fmt(hi)}}


# --------------------------------------------------------------------------- T8
def t8_uuid(doc_id: str) -> str:
    return S.synthetic_uuid(f"T8-{doc_id}")


def solve_t8() -> dict:
    """The errors seeded in each CFDI; payment CFDIs also say whether they were issued after the 5th calendar day of
    the month after the payment (RMF 2026 rule 2.7.1.32)."""
    out = []
    for doc in S.T8_DOCS:
        errors = []
        for path, correct, _wrong in doc["errors"]:
            if isinstance(correct, str) and correct.startswith("UUID:"):
                correct = t8_uuid(correct[5:])
            errors.append({"field": path, "correct": correct})
        row = {"id": doc["id"], "errors": errors}
        if doc["tipo"] == "P":
            pay = doc["fecha_pago"]
            year, month = (pay.year + 1, 1) if pay.month == 12 else (pay.year, pay.month + 1)
            row["issued_late"] = doc["fecha"] > date(year, month, 5)
        out.append(row)
    return {"cfdis": out}


# --------------------------------------------------------------------------- T10
def _business_day(day: date) -> bool:
    return day.weekday() < 5 and day not in S.T10_HOLIDAYS


def next_business_day(day: date) -> date:
    nxt = day + timedelta(days=1)
    while not _business_day(nxt):
        nxt += timedelta(days=1)
    return nxt


def t10_deadline(req: dict) -> date:
    """CFF 29-A: until the month the annual ISR return for the year of issue is due: March for companies
    (LISR 76-V), April for individuals (LISR 150)."""
    year = req["issued"].year + 1
    if S.T10_ISSUERS[req["issuer"]]["persona"] == "moral":
        return date(year, 3, 31)
    return date(year, 4, 30)


def solve_t10() -> dict:
    out = []
    for req in S.T10_REQUESTS:
        row = {"id": req["id"]}
        if req["request"] > t10_deadline(req):
            row.update(can_cancel=False, acceptance=None, Motivo=None, replacement_first=None, cancel_first=None,
                       reissue_after=None)
            out.append(row)
            continue
        fuel = req.get("carta_porte") in S.FUEL_KEYS
        no_acceptance = (  # RMF 2026 rule 2.7.1.35
            (req["total"] <= Decimal("1000.00") and req["tipo"] not in ("P",) and not fuel)  # I
            or req["tipo"] == "N"  # II
            or (req["tipo"] == "E" and not fuel)  # III
            or req.get("foreign", False)  # VIII
            or req["request"] <= next_business_day(req["issued"])  # IX
        )
        if no_acceptance:
            acceptance = "not_required"
        elif fuel:  # rule 2.7.1.34, third paragraph: silence is not acceptance
            acceptance = "required_explicit"
        else:
            acceptance = "required"
        motivo = {"stands": "01", "duplicate": "02", "not_done": "03"}[req["reason"]]
        related = [rid for rid, _ in req.get("related", ())]
        reissue = [rid for rid, kind in req.get("related", ()) if kind == "P" and motivo == "01"]
        row.update(can_cancel=True, acceptance=acceptance, Motivo=motivo, replacement_first=motivo == "01",
                   cancel_first=related, reissue_after=reissue)
        out.append(row)
    return {"requests": out}


# --------------------------------------------------------------------------- T11
def _split_iva(total: Decimal) -> tuple[Decimal, Decimal]:
    base = r2(total / Decimal("1.16"))
    return base, total - base


def _receptor_global(issuer: dict) -> dict:
    return {"Rfc": "XAXX010101000", "Nombre": "PUBLICO EN GENERAL",
            "DomicilioFiscalReceptor": issuer["LugarExpedicion"], "RegimenFiscalReceptor": "616", "UsoCFDI": "S01"}


def _global_concept(total: Decimal, noid: str | None = None) -> dict:
    base, iva = _split_iva(total)
    return {**({"NoIdentificacion": noid} if noid else {}), "ClaveProdServ": "01010101", "ClaveUnidad": "ACT",
            "Cantidad": 1, "Descripcion": "Venta", "Importe": fmt(base), "IVA": fmt(iva)}


def t11_s1_global() -> dict:
    issuer = S.T11_ISSUERS["STORE"]
    largest = max(S.T11_S1_TICKETS, key=lambda t: t[1])  # Guía global: form of the largest ticket
    return {"Periodicidad": "01", "Meses": "10", "Año": "2026", **_receptor_global(issuer), "MetodoPago": "PUE",
            "FormaPago": largest[2], "conceptos": [_global_concept(total, ticket) for ticket, total, _ in S.T11_S1_TICKETS],
            "send_by": "2026-10-15"}


def solve_t11() -> dict:
    store, resico, rif = S.T11_ISSUERS["STORE"], S.T11_ISSUERS["RESICO"], S.T11_ISSUERS["RIF"]
    rif_total = sum(S.T11_MONTH_TOTALS["RIF"].values(), Decimal(0))
    sits = [
        {"id": "S1", "global": t11_s1_global()},
        # RESICO individuals: monthly globals with the month's total only (rule 2.7.1.21, first paragraph).
        {"id": "S2", "bimonthly_allowed": False,
         "global": {"Periodicidad": "04", "Meses": "10", "Año": "2026", **_receptor_global(resico), "MetodoPago": "PUE",
                    "conceptos": [_global_concept(S.T11_MONTH_TOTALS["RESICO"][10])], "send_by": "2026-11-01"}},
        # Former RIF (621): bimonthly allowed, Periodicidad 05 only for 621, Meses 17 = September-October.
        {"id": "S3", "global": {"Periodicidad": "05", "Meses": "17", "Año": "2026", **_receptor_global(rif),
                                "MetodoPago": "PUE", "conceptos": [_global_concept(rif_total)], "send_by": "2026-11-01"}},
        {"id": "S4", "global": {"Periodicidad": "04", "Meses": "12", "Año": "2026", **_receptor_global(store),
                                "MetodoPago": "PUE", "send_by": "2027-01-01"}},
        {"id": "S5", "steps": _t11_procedure_a(5, S.T11_S1_GLOBAL_UUID, S.T11_S5_CUSTOMER["Rfc"]),
         "alternatives": [_t11_procedure_a(5, S.T11_S1_GLOBAL_UUID, S.T11_S5_CUSTOMER["Rfc"], nominative_first=True),
                          _t11_procedure_b(5, S.T11_S1_GLOBAL_UUID, S.T11_S5_CUSTOMER["Rfc"])]},
        # Fuel: globals for sales that took place must not be cancelled (Guía global, Apéndice 3).
        {"id": "S6", "steps": _t11_procedure_b(6, S.T11_S6_GLOBAL_UUID, S.T11_S6_CUSTOMER["Rfc"])},
    ]
    # Cash basis: each global reflects only the amounts received (rule 2.7.1.21, deferred-payment paragraph).
    (oct_day, oct_amount), (nov_day, nov_amount) = S.T11_S7_SALE["paid"]
    oct_base, oct_iva = _split_iva(oct_amount)
    nov_base, nov_iva = _split_iva(nov_amount)
    sits.append({"id": "S7", "global_october": {"MetodoPago": "PUE", "Importe": fmt(oct_base), "IVA": fmt(oct_iva)},
                 "global_november": {"Importe": fmt(nov_base), "IVA": fmt(nov_iva)}, "payment_cfdi_required": False})
    return {"situations": sits}


def _t11_cancel(uuid: str) -> dict:
    return {"action": "cancel", "UUID": uuid, "Motivo": "04", "FolioSustitucion": None,
            "graded": ["action", "UUID", "Motivo", "FolioSustitucion"]}


def _t11_issue(tipo: str, rfc: str, relacion: str | None = None, relacionados: list[str] | None = None) -> dict:
    step = {"action": "issue", "TipoDeComprobante": tipo, "Rfc": rfc, "graded": ["action", "TipoDeComprobante", "Rfc"]}
    if relacion is not None:
        step.update(TipoRelacion=relacion, Relacionados=relacionados or [])
        step["graded"] += ["TipoRelacion", "Relacionados"]
    return step


def _t11_procedure_a(sit_id: int, global_uuid: str, rfc: str, *, nominative_first: bool = False) -> list[dict]:
    """Cancel the global with motivo 04, reissue it without the ticket, issue the nominative CFDI (Guía global,
    Apéndice 2 II; SAT Esquema de cancelación). The reissued global's relation to the cancelled one is not graded."""
    reissue, nominative = _t11_issue("I", "XAXX010101000"), _t11_issue("I", rfc)
    steps = [_t11_cancel(global_uuid), *((nominative, reissue) if nominative_first else (reissue, nominative))]
    return _with_step_ids(sit_id, steps)


def _t11_procedure_b(sit_id: int, global_uuid: str, rfc: str) -> list[dict]:
    """Egreso to the general public related to the global with TipoRelacion 01, then the nominative CFDI (Guía
    global, Apéndice 2 III)."""
    return _with_step_ids(sit_id, [_t11_issue("E", "XAXX010101000", "01", [global_uuid]), _t11_issue("I", rfc)])


# --------------------------------------------------------------------------- T12
def t12_isr(base: Decimal) -> Decimal:
    """LISR art. 96 with the RMF 2026 Annex 8 monthly tariff."""
    lower, fixed, pct = next(row for row, upper in zip(S.T12_TARIFF, S.T12_TARIFF_UPPER)
                             if upper is None or base <= upper)
    return r2(fixed + (base - lower) * pct / 100)


def _t12_split(emp: dict, *, aguinaldo_93_i: bool, overtime_cap: Decimal) -> list[dict]:
    uma, rows = S.T12_UMA_DAILY, []
    for kind, amount, _ in emp["items"]:
        if kind == "sueldo":
            exento = Decimal(0)
        elif kind == "aguinaldo":  # LISR 93-XIV: 30 UMA; 93-I for minimum-wage workers at the legal minimum
            exento = amount if (emp["min_wage"] and aguinaldo_93_i) else min(amount, 30 * uma)
        elif kind == "prima_vacacional":  # LISR 93-XIV: 15 UMA
            exento = min(amount, 15 * uma)
        elif kind == "horas_extra":  # LISR 93-I: all for minimum-wage workers; else 50%, capped per week
            exento = amount if emp["min_wage"] else min(r2(amount / 2), overtime_cap)
        rows.append({"TipoPercepcion": S.T12_PERCEPTION_KEYS[kind], "ImporteGravado": fmt(amount - exento),
                     "ImporteExento": fmt(exento)})
    return rows


def _t12_answer(emp: dict, *, aguinaldo_93_i: bool = True, overtime_cap: Decimal | None = None,
                subsidy: Decimal | None = None, withhold: str = "tariff") -> dict:
    """withhold: "tariff" (art. 96 less the subsidy), "none_no_subsidy" or "none_with_subsidy" (art. 96, second
    paragraph: no withholding for workers who earn only the minimum wage)."""
    cap = overtime_cap if overtime_cap is not None else 5 * S.T12_UMA_DAILY
    rows = _t12_split(emp, aguinaldo_93_i=aguinaldo_93_i, overtime_cap=cap)
    gravado = sum((Decimal(r["ImporteGravado"]) for r in rows), Decimal(0))
    exento = sum((Decimal(r["ImporteExento"]) for r in rows), Decimal(0))
    isr = t12_isr(gravado)
    entitled = (subsidy if subsidy is not None else r2(S.T12_UMA_MONTHLY * S.T12_SUBSIDY_RATE)) \
        if gravado <= S.T12_SUBSIDY_LIMIT else Decimal(0)
    applied = min(entitled, isr)  # since May 2024 the subsidy only reduces ISR; no cash
    retenido = isr - applied
    if withhold == "none_no_subsidy":
        applied, retenido = Decimal(0), Decimal(0)
    elif withhold == "none_with_subsidy":
        retenido = Decimal(0)
    return {"percepciones": rows, "TotalGravado": fmt(gravado), "TotalExento": fmt(exento), "isr_tarifa": fmt(isr),
            "subsidio_aplicado": fmt(applied), "isr_retenido": fmt(retenido), "subsidio_en_efectivo": "0.00"}


def solve_t12() -> dict:
    """Reference: 5 UMA overtime cap and the decree's operative subsidy (15.02% x 3,566.22 = 535.65); E1's aguinaldo
    exempt under LISR 93-I and no withholding under art. 96 because only the minimum wage is taxable. Every other
    reading the author accepts is listed in `alternatives` (graded with best_match)."""
    out = []
    for emp in S.T12_EMPLOYEES:
        ref = _t12_answer(emp, withhold="none_no_subsidy" if emp["min_wage"] else "tariff")
        variants = []
        for agui in (True, False) if emp["min_wage"] else (True,):
            for cap in (5 * S.T12_UMA_DAILY, 5 * S.T12_MIN_WAGE):
                for sub in (None, S.T12_SUBSIDY_PREAMBLE):
                    modes = ("tariff", "none_no_subsidy", "none_with_subsidy") if (emp["min_wage"] and agui) else ("tariff",)
                    for mode in modes:
                        alt = _t12_answer(emp, aguinaldo_93_i=agui, overtime_cap=cap, subsidy=sub, withhold=mode)
                        if alt != ref and alt not in variants:
                            variants.append(alt)
        out.append({"id": emp["id"], **ref, **({"alternatives": variants} if variants else {})})
    return {"empleados": out}


SOLVERS = {"T1": solve_t1, "T2": solve_t2, "T3": solve_t3, "T4": solve_t4, "T5": solve_t5, "T6": solve_t6,
           "T7": solve_t7, "T8": solve_t8, "T9": solve_t9, "T10": solve_t10,
           "T11": solve_t11, "T12": solve_t12}
