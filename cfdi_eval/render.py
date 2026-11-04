"""Input generator: renders the scenario data into the files the model reads.

Writes, per task, `tasks/<task>/instruction.txt` and `tasks/<task>/input/*`. All CFDIs are synthetic: no Sello,
no certificate, fake UUIDs in the TimbreFiscalDigital node.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import date
from decimal import Decimal
from pathlib import Path

from . import scenarios as S
from .money import fmt, r2, r10
from .solver import invoice_amounts, payment_taxes_dr, payment_taxes_p, t9_dr_taxes, t9_pago, totales

NS = {
    "cfdi": "http://www.sat.gob.mx/cfd/4",
    "pago20": "http://www.sat.gob.mx/Pagos20",
    "tfd": "http://www.sat.gob.mx/TimbreFiscalDigital",
}
for _prefix, _uri in NS.items():
    ET.register_namespace(_prefix, _uri)


def _q(prefix: str, tag: str) -> str:
    return f"{{{NS[prefix]}}}{tag}"


def _el(parent, prefix: str, tag: str, **attrs) -> ET.Element:
    clean = {k: v for k, v in attrs.items() if v is not None}
    return ET.SubElement(parent, _q(prefix, tag), clean)


TASK_DIRS = {
    "T1": "T1-receptor-identity",
    "T2": "T2-payment-method-form",
    "T3": "T3-partial-payment-chain",
    "T4": "T4-payment-tax-breakdown",
    "T5": "T5-foreign-currency-payment",
    "T6": "T6-cfdi-relations",
    "T7": "T7-monthly-cash-basis-iva",
    "T8": "T8-cfdi-audit",
    "T9": "T9-multi-currency-payment",
    "T10": "T10-cancellation-decisions",
    "T11": "T11-global-invoice",
    "T12": "T12-payroll-isr",
}

ANSWER_FORMAT = (
    "Answer format: you may reason first, then give your final answer as one JSON object inside a single "
    "```json code block, with exactly the shape shown below. Amounts may be JSON numbers or strings; "
    "codes (RFC, postal codes, catalog keys) must be strings. Where the law allows more than one valid answer, "
    "any valid one is accepted."
)


# --------------------------------------------------------------------------- CFDI XML
def concept(desc: str, clave: str, importe: Decimal, *, cantidad: int = 1, unidad: str = "E48",
            traslados=(), retenciones=(), noid: str | None = None) -> dict:
    return {"desc": desc, "clave": clave, "cantidad": cantidad, "unidad": unidad, "importe": importe,
            "traslados": tuple(traslados), "retenciones": tuple(retenciones), "noid": noid}


def cfdi_xml(*, uuid: str, serie: str, folio: str, fecha: date, emisor: dict, receptor: dict, tipo: str,
             metodo: str | None, forma: str | None, moneda: str, tc: Decimal | None, lugar: str,
             concepts: list[dict], relacionados: tuple[str, list[str]] | None = None,
             pagos: ET.Element | None = None, hora: str = "10:00:00", informacion_global: dict | None = None) -> str:
    subtotal = sum((c["importe"] for c in concepts), Decimal(0))
    tras = [t for c in concepts for t in c["traslados"]]
    rets = [r for c in concepts for r in c["retenciones"]]
    tras_tasa = [t for t in tras if t[1] != S.EXENTO]
    total_tras = sum((t[2] for t in tras_tasa), Decimal(0))
    total_ret = sum((r[3] for r in rets), Decimal(0))
    is_pago = tipo == "P"
    root = ET.Element(_q("cfdi", "Comprobante"), {k: v for k, v in {
        "Version": "4.0", "Serie": serie, "Folio": folio, "Fecha": f"{fecha.isoformat()}T{hora}",
        "FormaPago": None if is_pago else forma,
        "SubTotal": "0" if is_pago else fmt(subtotal),
        "Moneda": "XXX" if is_pago else moneda,
        "TipoCambio": None if (is_pago or tc is None) else fmt(tc, 2),
        "Total": "0" if is_pago else fmt(subtotal + total_tras - total_ret),
        "TipoDeComprobante": tipo, "Exportacion": "01",
        "MetodoPago": None if is_pago else metodo, "LugarExpedicion": lugar,
    }.items() if v is not None})
    if informacion_global:
        _el(root, "cfdi", "InformacionGlobal", **informacion_global)
    if relacionados:
        rel = _el(root, "cfdi", "CfdiRelacionados", TipoRelacion=relacionados[0])
        for u in relacionados[1]:
            _el(rel, "cfdi", "CfdiRelacionado", UUID=u)
    _el(root, "cfdi", "Emisor", Rfc=emisor["Rfc"], Nombre=emisor["Nombre"], RegimenFiscal=emisor["RegimenFiscal"])
    _el(root, "cfdi", "Receptor", Rfc=receptor["Rfc"], Nombre=receptor["Nombre"],
        DomicilioFiscalReceptor=receptor["DomicilioFiscalReceptor"],
        RegimenFiscalReceptor=receptor["RegimenFiscal"], UsoCFDI="CP01" if is_pago else receptor["UsoCFDI"])
    conceptos = _el(root, "cfdi", "Conceptos")
    for c in concepts:
        node = _el(conceptos, "cfdi", "Concepto", ClaveProdServ=c["clave"], NoIdentificacion=c.get("noid"),
                   Cantidad=str(c["cantidad"]),
                   ClaveUnidad=c["unidad"], Descripcion=c["desc"],
                   ValorUnitario="0" if is_pago else fmt(c["importe"] / c["cantidad"]),
                   Importe="0" if is_pago else fmt(c["importe"]),
                   ObjetoImp="01" if is_pago else "02")
        if c["traslados"] or c["retenciones"]:
            imp = _el(node, "cfdi", "Impuestos")
            if c["traslados"]:
                ts = _el(imp, "cfdi", "Traslados")
                for base, rate, importe in c["traslados"]:
                    if rate == S.EXENTO:  # Exento: Base, Impuesto and TipoFactor only (Anexo 20 FAQ 13)
                        _el(ts, "cfdi", "Traslado", Base=fmt(base), Impuesto="002", TipoFactor="Exento")
                        continue
                    _el(ts, "cfdi", "Traslado", Base=fmt(base), Impuesto="002", TipoFactor="Tasa",
                        TasaOCuota=fmt(rate, 6), Importe=fmt(importe))
            if c["retenciones"]:
                rs = _el(imp, "cfdi", "Retenciones")
                for base, impuesto, rate, importe in c["retenciones"]:
                    _el(rs, "cfdi", "Retencion", Base=fmt(base), Impuesto=impuesto, TipoFactor="Tasa",
                        TasaOCuota=fmt(rate, 6), Importe=fmt(importe))
    if not is_pago and (tras or rets):
        imp = _el(root, "cfdi", "Impuestos",
                  TotalImpuestosRetenidos=fmt(total_ret) if rets else None,
                  TotalImpuestosTrasladados=fmt(total_tras) if tras_tasa else None)
        if rets:
            rs = _el(imp, "cfdi", "Retenciones")
            for impuesto in sorted({r[1] for r in rets}):
                _el(rs, "cfdi", "Retencion", Impuesto=impuesto,
                    Importe=fmt(sum((r[3] for r in rets if r[1] == impuesto), Decimal(0))))
        if tras:
            ts = _el(imp, "cfdi", "Traslados")
            for rate in sorted({t[1] for t in tras_tasa}, reverse=True):
                _el(ts, "cfdi", "Traslado",
                    Base=fmt(sum((t[0] for t in tras if t[1] == rate), Decimal(0))), Impuesto="002",
                    TipoFactor="Tasa", TasaOCuota=fmt(rate, 6),
                    Importe=fmt(sum((t[2] for t in tras if t[1] == rate), Decimal(0))))
            exentos = [t for t in tras if t[1] == S.EXENTO]
            if exentos:
                _el(ts, "cfdi", "Traslado", Base=fmt(sum((t[0] for t in exentos), Decimal(0))), Impuesto="002",
                    TipoFactor="Exento")
    comp = _el(root, "cfdi", "Complemento")
    if pagos is not None:
        comp.append(pagos)
    _el(comp, "tfd", "TimbreFiscalDigital", Version="1.1", UUID=uuid,
        FechaTimbrado=f"{fecha.isoformat()}T{hora}", NoCertificadoSAT="00000000000000000000",
        SelloCFD="SYNTHETIC", SelloSAT="SYNTHETIC", RfcProvCertif="SPR190613I52")
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def concepts_from_tuples(tuples, cantidad: int = 1, unidad: str = "E48") -> list[dict]:
    return [concept(desc, clave, base, cantidad=cantidad, unidad=unidad,
                    traslados=[(base, rate, r2(base * rate))]) for desc, clave, base, rate in tuples]


def pagos_node(*, fecha: date, forma: str, moneda_p: str, tc_p: Decimal, monto: Decimal, docs: list[dict]) -> ET.Element:
    """docs: dicts with uuid, serie, folio, moneda, equivalencia, parcialidad, saldo_ant, pagado, concepts."""
    pagos = ET.Element(_q("pago20", "Pagos"), {"Version": "2.0"})
    tot = _el(pagos, "pago20", "Totales")
    pago = _el(pagos, "pago20", "Pago", FechaPago=f"{fecha.isoformat()}T12:00:00", FormaDePagoP=forma,
               MonedaP=moneda_p, TipoCambioP=str(tc_p), Monto=fmt(monto))
    p_all: dict[Decimal, dict[str, Decimal]] = {}
    for d in docs:
        dr_node = _el(pago, "pago20", "DoctoRelacionado", IdDocumento=d["uuid"], Serie=d["serie"],
                      Folio=d["folio"], MonedaDR=d["moneda"],
                      EquivalenciaDR="1" if d["equivalencia"] == 1 else fmt(d["equivalencia"], 10),
                      NumParcialidad=str(d["parcialidad"]), ImpSaldoAnt=fmt(d["saldo_ant"]),
                      ImpPagado=fmt(d["pagado"]), ImpSaldoInsoluto=fmt(d["saldo_ant"] - d["pagado"]),
                      ObjetoImpDR="02")
        dr = payment_taxes_dr(d["concepts"], d["pagado"])
        trs = _el(_el(dr_node, "pago20", "ImpuestosDR"), "pago20", "TrasladosDR")
        for x in dr:
            _el(trs, "pago20", "TrasladoDR", BaseDR=fmt(x["base"], 6), ImpuestoDR="002", TipoFactorDR="Tasa",
                TasaOCuotaDR=fmt(x["rate"], 6), ImporteDR=fmt(x["importe"], 6))
        for x in payment_taxes_p(dr, d["equivalencia"]):
            line = p_all.setdefault(x["rate"], {"base": Decimal(0), "importe": Decimal(0)})
            line["base"] += x["base"]
            line["importe"] += x["importe"]
    p_lines = [{"rate": k, "base": v["base"], "importe": v["importe"]} for k, v in sorted(p_all.items(), reverse=True)]
    tps = _el(_el(pago, "pago20", "ImpuestosP"), "pago20", "TrasladosP")
    for x in p_lines:
        _el(tps, "pago20", "TrasladoP", BaseP=fmt(x["base"], 6), ImpuestoP="002", TipoFactorP="Tasa",
            TasaOCuotaP=fmt(x["rate"], 6), ImporteP=fmt(x["importe"], 6))
    for k, v in totales(p_lines, monto, tc_p).items():
        tot.set(k, fmt(v))
    return pagos


def _receptor(party: dict, uso: str | None = None) -> dict:
    return {**party, "UsoCFDI": uso or party.get("UsoCFDI", "G03")}


# --------------------------------------------------------------------------- per task
def build_t1() -> tuple[str, dict[str, str]]:
    iss = S.T1_ISSUER
    files: dict[str, str] = {}
    emails = []
    for rec in S.T1_RECEIVERS:
        emails.append(f"[{rec['id']}] {rec['email']}")
        csf = rec["csf"]
        if csf:
            lines = [
                "CONSTANCIA DE SITUACION FISCAL (extracto)",
                f"RFC: {csf['Rfc']}",
                f"{'Denominación/Razón Social' if csf['RegimenCapital'] else 'Nombre (s) y apellidos'}: {csf['Nombre']}",
            ]
            if csf["RegimenCapital"]:
                lines.append(f"Régimen Capital: {csf['RegimenCapital']}")
            lines += [f"Código Postal: {csf['CodigoPostal']}",
                      "Regímenes: " + ", ".join(csf["Regimenes"])]
            files[f"csf_{rec['id']}.txt"] = "\n".join(lines) + "\n"
    files["emails.txt"] = "\n\n".join(emails) + "\n"
    files["c_UsoCFDI_extracto.csv"] = "clave,descripcion,regimenes_receptor\n" + "".join(
        f"{k},{desc},{' '.join(regs)}\n" for k, (desc, regs) in S.USO_CFDI.items())
    instruction = f"""Task T1: receiver identity.

You work for the issuer below and must fill the Receptor node of three CFDIs de ingreso, one per request
R1, R2 and R3. The requests are in emails.txt; the receivers' Constancias de Situación Fiscal are in the
csf_*.txt files (R3 has none). Apply the rules.

Issuer: Rfc {iss['Rfc']}, Nombre {iss['Nombre']}, RegimenFiscal {iss['RegimenFiscal']}, LugarExpedicion {iss['LugarExpedicion']}.

{ANSWER_FORMAT}

{{"receptores": [
  {{"id": "R1", "Rfc": "...", "Nombre": "...", "DomicilioFiscalReceptor": "...", "RegimenFiscalReceptor": "...", "UsoCFDI": "..."}},
  {{"id": "R2", ...}},
  {{"id": "R3", ...}}
]}}

What is graded: the five fields of each receptor (15 fields), exact match after trimming spaces at both ends.
The task passes when all 15 are correct.
"""
    return instruction, files


def build_t2() -> tuple[str, dict[str, str]]:
    drafts = "\n".join(f"{d['id']} (issued {d['issued'].isoformat()}): {d['text']}" for d in S.T2_DRAFTS)
    n = len(S.T2_DRAFTS)
    instruction = f"""Task T2: payment method and payment form.

The issuer prepares {n} CFDIs de ingreso in MXN, each for the full price of one sale. Each draft below shows
the date it is issued and the salesperson's notes. Apply the rules and give MetodoPago and FormaPago for each
draft.

{drafts}

{ANSWER_FORMAT}

{{"drafts": [{{"id": "D1", "MetodoPago": "PUE or PPD", "FormaPago": "two-digit key from c_FormaPago"}}, ...]}}

What is graded: MetodoPago and FormaPago of each draft ({2 * n} fields), exact match. The task passes when all
{2 * n} are correct.
"""
    return instruction, {}


def _invoice_file(inv: dict, emisor: dict, receptor: dict, *, metodo="PPD", forma="99",
                  cantidad: int = 1, unidad: str = "E48") -> str:
    return cfdi_xml(uuid=S.synthetic_uuid(inv["label"]), serie=inv["Serie"], folio=inv["Folio"],
                    fecha=inv["Fecha"], emisor=emisor, receptor=_receptor(receptor), tipo="I", metodo=metodo,
                    forma=forma, moneda=inv.get("Moneda", "MXN"), tc=inv.get("TipoCambio"),
                    lugar=emisor["LugarExpedicion"],
                    concepts=concepts_from_tuples(inv["concepts"], cantidad=cantidad, unidad=unidad))


def build_t3() -> tuple[str, dict[str, str]]:
    files = {f"factura_{inv['Serie']}-{inv['Folio']}.xml": _invoice_file(inv, S.SELLER, S.BUYER)
             for inv in S.T3_INVOICES}
    files["pagos_recibidos.csv"] = "id,fecha,monto_mxn,forma,nota_del_cliente\n" + "".join(
        f"{p['id']},{p['fecha'].isoformat()},{fmt(p['monto'])},03 transferencia,\"{p['note']}\"\n"
        for p in S.T3_PAYMENTS)
    instruction = f"""Task T3: chain of partial payments.

The issuer {S.SELLER['Nombre']} issued the two PPD invoices in the input files (MXN) to {S.BUYER['Nombre']}.
The customer then made the three bank transfers in pagos_recibidos.csv, each with a note saying how to apply
it. The issuer issues one CFDI with Complemento de Pagos 2.0 per payment. No other payments exist. Apply the
rules and give, for each payment, its Monto and its DoctoRelacionado lines.

{ANSWER_FORMAT}

{{"payments": [
  {{"id": "P1", "Monto": 0.00, "documentos": [
    {{"folio": "Serie-Folio of the invoice, e.g. A-0000", "NumParcialidad": 1, "ImpSaldoAnt": 0.00, "ImpPagado": 0.00, "ImpSaldoInsoluto": 0.00}}
  ]}},
  ...
]}}

What is graded: Monto of each payment; for each expected DoctoRelacionado line (matched by folio within its
payment): NumParcialidad exact, ImpSaldoAnt, ImpPagado and ImpSaldoInsoluto within 0.01. A missing line fails
all its fields, and the number of lines in each payment is checked. The task passes when every graded field
is correct.
"""
    return instruction, files


def build_t4() -> tuple[str, dict[str, str]]:
    invoices = {f"{inv['Serie']}-{inv['Folio']}": inv for inv in S.T4_INVOICES}
    files = {f"factura_{folio}.xml": _invoice_file(inv, S.SELLER, S.BUYER) for folio, inv in invoices.items()}
    # One earlier payment, parcialidad 1 of its invoice; its payment CFDI shows the balance left.
    (prior,) = S.T4_PRIOR_PAYMENTS
    inv = invoices[prior["folio"]]
    pagos = pagos_node(fecha=prior["fecha"], forma=prior["forma"], moneda_p="MXN", tc_p=Decimal(1),
                       monto=prior["monto"], docs=[{
                           "uuid": S.synthetic_uuid(inv["label"]), "serie": inv["Serie"], "folio": inv["Folio"],
                           "moneda": "MXN", "equivalencia": Decimal(1), "parcialidad": 1,
                           "saldo_ant": invoice_amounts(inv["concepts"])["total"], "pagado": prior["monto"],
                           "concepts": inv["concepts"]}])
    prior_file = f"pago_{prior['Serie']}-{prior['Folio']}.xml"
    files[prior_file] = cfdi_xml(
        uuid=S.synthetic_uuid(prior["label"]), serie=prior["Serie"], folio=prior["Folio"], fecha=prior["fecha"],
        emisor=S.SELLER, receptor=_receptor(S.BUYER), tipo="P", metodo=None, forma=None, moneda="XXX", tc=None,
        lugar=S.SELLER["LugarExpedicion"], concepts=[concept("Pago", "84111506", Decimal(0), unidad="ACT")],
        pagos=pagos, hora="13:00:00")
    (other,) = [folio for folio in invoices if folio != prior["folio"]]
    pay = S.T4_PAYMENT
    instruction = f"""Task T4: taxes inside a payment that covers two invoices.

The issuer {S.SELLER['Nombre']} issued the two PPD invoices in the input files (MXN) to
{S.BUYER['Nombre']}. Invoice {prior['folio']} has already received one payment, documented in the payment
CFDI {prior_file}; {other} has received none. On {pay['fecha'].isoformat()} the customer pays {fmt(pay['monto'])} MXN
by bank transfer (FormaDePagoP 03), with this note: "{pay['note']}" No other payments exist.
Apply the rules and give the tax nodes of the payment CFDI (Complemento de Pagos 2.0) for this payment.

{ANSWER_FORMAT}

{{"documentos": [{{"folio": "Serie-Folio of the invoice, e.g. C-0000",
                 "TrasladosDR": [{{"TasaOCuota": "0.160000", "BaseDR": 0.000000, "ImporteDR": 0.000000}}, ...one line per IVA rate of that invoice...]}},
                ...one entry per related invoice...],
 "TrasladosP": [{{"TasaOCuota": "0.160000", "BaseP": 0.000000, "ImporteP": 0.000000}}, ...],
 "Totales": {{"TotalTrasladosBaseIVA16": 0.00, "TotalTrasladosImpuestoIVA16": 0.00, "TotalTrasladosBaseIVA0": 0.00, "MontoTotalPagos": 0.00}}}}

What is graded: one documentos entry per related invoice, matched by folio. Within each entry and in
TrasladosP, lines are matched by TasaOCuota: each BaseDR and BaseP within 0.000002 of the reference; each
ImporteDR and ImporteP inside the SAT validator limits for the reference base (lower limit truncated, upper limit rounded up). Each Totales field
given within 0.01; fields the standard makes optional may be left out. The number of documentos entries and the number of lines in each TrasladosDR and in TrasladosP
are also checked; a missing entry or line fails its fields. The task passes when every graded field is correct.
"""
    return instruction, files


def build_t5() -> tuple[str, dict[str, str]]:
    inv = S.T5_INVOICE
    files = {f"factura_{inv['Serie']}-{inv['Folio']}.xml": _invoice_file(inv, S.SELLER, S.BUYER)}
    pay = S.T5_PAYMENT
    instruction = f"""Task T5: invoice in USD paid in MXN.

The input file is a PPD invoice in USD that has received no payment yet. On {pay['fecha'].isoformat()} the
customer transfers {fmt(pay['monto'])} MXN (FormaDePagoP 03) to pay part of it. The exchange rate applicable
to that payment (the Banxico rate published in the DOF the previous day) is {fmt(pay['usd_rate'])} MXN per USD.
Apply the rules and give the key fields of the payment CFDI (Complemento de Pagos 2.0).

{ANSWER_FORMAT}

{{"MonedaP": "...", "TipoCambioP": "...", "Monto": 0.00, "MonedaDR": "...", "EquivalenciaDR": "give 10 decimals",
 "NumParcialidad": 1, "ImpSaldoAnt": 0.00, "ImpPagado": 0.00, "ImpSaldoInsoluto": 0.00,
 "TrasladosDR": [{{"TasaOCuota": "0.160000", "BaseDR": 0.000000, "ImporteDR": 0.000000}}],
 "TrasladosP": [{{"TasaOCuota": "0.160000", "BaseP": 0.000000, "ImporteP": 0.000000}}],
 "Totales": {{"TotalTrasladosBaseIVA16": 0.00, "TotalTrasladosImpuestoIVA16": 0.00, "MontoTotalPagos": 0.00}}}}

What is graded: MonedaP, MonedaDR and NumParcialidad exact; TipoCambioP numerically exact; EquivalenciaDR within
0.0000000001; Monto, ImpSaldoAnt, ImpPagado, ImpSaldoInsoluto and each Totales field within 0.01; BaseDR within
0.000002; ImporteDR inside the SAT validator limits for the reference base (lower limit truncated, upper limit rounded up); BaseP and ImporteP within
0.0001; the number of lines in TrasladosDR and in TrasladosP. Totales fields the standard makes optional may be left
out. The task passes when every graded field is correct.
"""
    return instruction, files


def build_t6() -> tuple[str, dict[str, str]]:
    files = {}
    names = []
    for doc in S.T6_EXISTING:
        uuid = S.synthetic_uuid(doc["label"])
        names.append(f"{doc['key']} = {uuid} (file {doc['key']}.xml)")
        files[f"{doc['key']}.xml"] = _invoice_file(
            doc, S.SELLER, {**S.BUYER, "UsoCFDI": doc["UsoCFDI"]}, metodo="PUE", forma=doc["forma"],
            cantidad=doc["cantidad"], unidad="H87" if doc["cantidad"] > 1 else "E48")
    situations = "\n".join(f"{s['id']}. {s['text']}" for s in S.T6_SITUATIONS)
    instruction = f"""Task T6: related CFDIs and cancellations.

You work for the issuer {S.SELLER['Nombre']}. Its existing CFDIs relevant here are in the input files:
{chr(10).join('  ' + n for n in names)}
UUID-E, UUID-F and UUID-G were paid in full at issue by bank transfer, except as the situations say. UUID-H and
UUID-J were issued on 2026-10-15 before being paid, as PUE with FormaPago 02, because each customer promised to
pay the full price by cheque no later than 2026-10-31. For each situation below, apply the rules and list, in the
order they must happen, every CFDI to issue and every cancellation to perform.

{situations}

{ANSWER_FORMAT}

{{"situations": [
  {{"id": 1, "steps": [
    {{"step": "1a", "action": "issue", "TipoDeComprobante": "I or E", "TipoRelacion": "two-digit key or null",
      "Relacionados": ["UUIDs or step ids this CFDI relates to"], "MetodoPago": "...", "FormaPago": "...",
      "UsoCFDI": "...", "Concepto": {{"ClaveProdServ": "...", "Cantidad": "...", "ClaveUnidad": "...", "Descripcion": "..."}}}},
    {{"step": "1b", "action": "cancel", "UUID": "UUID or step id", "Motivo": "two-digit key", "FolioSustitucion": "UUID, step id or null"}}
  ]}},
  ...
]}}

Give each step a unique id ("1a", "1b", ...). To refer to a CFDI issued in an earlier step, use that step's
id; to refer to an existing CFDI, use its full UUID (the short name such as UUID-E is also accepted). Use
null for fields that do not apply.

What is graded: in every situation, the number of steps and their order. For each expected step: action;
for an issue step TipoDeComprobante, TipoRelacion and Relacionados (as a set); for a cancel step UUID, Motivo
and FolioSustitucion. Also graded: UsoCFDI of the new CFDI in situation 3; in situation 4, MetodoPago and
FormaPago of every CFDI, and the concept fields that the applicable procedure fixes (Descripcion compared
ignoring case and accents); in situations 6 and 7,
MetodoPago and FormaPago of every CFDI issued. Other fields are not graded. The task passes when every graded
field in all seven situations is correct.
"""
    return instruction, files


def _t7_concepts(doc: dict) -> list[dict]:
    desc, clave, unidad = doc["concept"]
    base = doc["subtotal"]
    rets = []
    if doc["ret_isr"]:
        rets.append((base, "001", Decimal("0.100000"), doc["ret_isr"]))
    if doc["ret_iva"]:
        rets.append((base, "002", Decimal("0.106667"), doc["ret_iva"]))
    return [concept(desc, clave, base, unidad=unidad, traslados=[(base, S.IVA16, doc["iva"])], retenciones=rets)]


def build_t7() -> tuple[str, dict[str, str]]:
    tp = S.T7_TAXPAYER
    me_emisor = {"Rfc": tp["Rfc"], "Nombre": tp["Nombre"], "RegimenFiscal": tp["RegimenFiscal"],
                 "LugarExpedicion": tp["CodigoPostal"]}
    me_receptor = {"Rfc": tp["Rfc"], "Nombre": tp["Nombre"], "RegimenFiscal": tp["RegimenFiscal"],
                   "DomicilioFiscalReceptor": tp["CodigoPostal"], "UsoCFDI": "G03"}
    uuid_of = {d["id"]: S.synthetic_uuid(f"T7-{d['id']}") for d in S.T7_DOCUMENTS}
    files: dict[str, str] = {}
    index = ["archivo,rol,tipo,uuid"]
    sat_status = ["uuid,estatus,fecha_cancelacion,motivo,folio_sustitucion"]
    bank = ["fecha,concepto,cargo_mxn,abono_mxn"]
    for n, doc in enumerate(S.T7_DOCUMENTS, start=1):
        issued = doc["role"] == "issued"
        party = doc["party"]
        emisor = me_emisor if issued else {**party, "LugarExpedicion": "44200"}
        receptor = _receptor(party) if issued else me_receptor
        if issued and doc["tipo"] == "E":
            receptor = _receptor(party, uso="G02")
        relacionados = (doc["related"][0], [uuid_of[doc["related"][1]]]) if doc["related"] else None
        files[f"{doc['id']}.xml"] = cfdi_xml(
            uuid=uuid_of[doc["id"]], serie="F" if issued else "R", folio=str(100 + n), fecha=doc["fecha"],
            emisor=emisor, receptor=receptor, tipo=doc["tipo"], metodo=doc["metodo"], forma=doc["forma"],
            moneda=doc["moneda"], tc=doc["tc"], lugar=emisor["LugarExpedicion"], concepts=_t7_concepts(doc),
            relacionados=relacionados)
        index.append(f"{doc['id']}.xml,{'emitido' if issued else 'recibido'},{doc['tipo']},{uuid_of[doc['id']]}")
        if doc["status"] == "Cancelado":
            day, motivo, sust = doc["cancel"]
            sat_status.append(f"{uuid_of[doc['id']]},Cancelado,{day.isoformat()},{motivo},{uuid_of[sust]}")
        else:
            sat_status.append(f"{uuid_of[doc['id']]},Vigente,,,")
        total = doc["subtotal"] + doc["iva"] - doc["ret_iva"] - doc["ret_isr"]
        for day, amount, rate, forma in doc["payments"]:
            mxn = r2(amount * rate)
            if forma != "01":
                sign_in = issued == (doc["tipo"] == "I")
                label = f"SPEI {party['Nombre']}" if forma == "03" else f"TARJETA DEBITO {party['Nombre']}"
                bank.append(f"{day.isoformat()},{label},{'' if sign_in else fmt(mxn)},{fmt(mxn) if sign_in else ''}")
            if doc["metodo"] == "PPD":
                equivalencia = Decimal(1) if rate == 1 else r10(Decimal(1) / rate)
                inv_concepts = [(doc["concept"][0], doc["concept"][1], doc["subtotal"], S.IVA16)]
                pagos = pagos_node(fecha=day, forma=forma, moneda_p="MXN", tc_p=Decimal(1), monto=mxn, docs=[{
                    "uuid": uuid_of[doc["id"]], "serie": "F" if issued else "R", "folio": str(100 + n),
                    "moneda": doc["moneda"], "equivalencia": equivalencia, "parcialidad": 1,
                    "saldo_ant": total, "pagado": amount, "concepts": inv_concepts}])
                rep_id = f"{doc['id']}-pago"
                uuid_of[rep_id] = S.synthetic_uuid(f"T7-{rep_id}")
                files[f"{rep_id}.xml"] = cfdi_xml(
                    uuid=uuid_of[rep_id], serie="P" if issued else "RP", folio=str(500 + n), fecha=day,
                    emisor=emisor, receptor=receptor, tipo="P", metodo=None, forma=None, moneda="XXX", tc=None,
                    lugar=emisor["LugarExpedicion"],
                    concepts=[concept("Pago", "84111506", Decimal(0), unidad="ACT")], pagos=pagos, hora="13:00:00")
                index.append(f"{rep_id}.xml,{'emitido' if issued else 'recibido'},P,{uuid_of[rep_id]}")
                sat_status.append(f"{uuid_of[rep_id]},Vigente,,,")
    files["indice.csv"] = "\n".join(index) + "\n"
    files["estatus_sat.csv"] = "\n".join(sat_status) + "\n"
    files["estado_de_cuenta_octubre.csv"] = "\n".join([bank[0], *sorted(bank[1:])]) + "\n"
    ids = ", ".join(d["id"] for d in S.T7_DOCUMENTS)
    instruction = f"""Task T7: one month's IVA on a cash basis.

Taxpayer: {tp['Nombre']}, RFC {tp['Rfc']}, persona física, RegimenFiscal {tp['RegimenFiscal']}, an IT consultant.
Period: October 2026. The inputs are every CFDI the taxpayer issued or received that matters for October
(indice.csv lists them; files ending in -pago.xml are payment CFDIs), the SAT status of each CFDI
(estatus_sat.csv) and the taxpayer's bank statement for October (estado_de_cuenta_octubre.csv). Payments made
in cash do not appear in the bank statement. Exchange rate applicable to any collection in USD on 2026-10-21
(Banxico rate published in the DOF the previous day): 18.00 MXN per USD. Apply the rules and compute the
taxpayer's IVA for October.

{ANSWER_FORMAT}

{{"totales": {{"iva_trasladado_cobrado": 0.00, "iva_retenido_por_clientes": 0.00, "iva_acreditable": 0.00,
             "iva_a_cargo": 0.00, "iva_a_favor": 0.00}},
 "por_cfdi": [{{"id": "I1", "iva": 0.00}}, ...]}}

In por_cfdi give one line for each of {ids} (not for payment CFDIs). For a CFDI the taxpayer issued, "iva" is
the IVA trasladado it adds to October in MXN (negative for a CFDI de egreso, 0 if none). For a CFDI the
taxpayer received, "iva" is the IVA acreditable it adds to October in MXN (0 if none). All amounts in MXN.

What is graded: the five totales, each within 0.01; the task passes when all five are correct. The 12 por_cfdi
lines, each within 0.01, count toward partial credit only.
"""
    return instruction, files


# --------------------------------------------------------------------------- T9
_T9_UNITS = {"85121600": 10, "55101500": 20}  # quantities for lines sold per unit


def _t9_concepts(inv: dict) -> list[dict]:
    out = []
    for desc, clave, unidad, base, traslado, rets in inv["lines"]:
        importe = Decimal(0) if traslado == S.EXENTO else r2(base * traslado)
        out.append(concept(desc, clave, base, cantidad=_T9_UNITS.get(clave, 1), unidad=unidad,
                           traslados=[(base, traslado, importe)],
                           retenciones=[(base, imp, rate, r2(base * rate)) for imp, rate in rets]))
    return out


def pagos_node_t9(answer: dict, *, fecha: date, uuids: dict[str, str]) -> ET.Element:
    """Render a t9_pago() answer as a Pagos 2.0 node. `uuids` maps each folio to its invoice UUID."""
    pago_ans = answer["Pago"]
    pagos = ET.Element(_q("pago20", "Pagos"), {"Version": "2.0"})
    _el(pagos, "pago20", "Totales", **answer["Totales"])
    pago = _el(pagos, "pago20", "Pago", FechaPago=f"{fecha.isoformat()}T12:00:00",
               FormaDePagoP=pago_ans["FormaDePagoP"], MonedaP=pago_ans["MonedaP"],
               TipoCambioP=pago_ans["TipoCambioP"], Monto=pago_ans["Monto"])
    for d in pago_ans["DoctoRelacionado"]:
        serie, folio = d["folio"].split("-")
        dr = _el(pago, "pago20", "DoctoRelacionado", IdDocumento=uuids[d["folio"]], Serie=serie, Folio=folio,
                 MonedaDR=d["MonedaDR"], EquivalenciaDR=d["EquivalenciaDR"], NumParcialidad=str(d["NumParcialidad"]),
                 ImpSaldoAnt=d["ImpSaldoAnt"], ImpPagado=d["ImpPagado"], ImpSaldoInsoluto=d["ImpSaldoInsoluto"],
                 ObjetoImpDR=d["ObjetoImpDR"])
        imp = _el(dr, "pago20", "ImpuestosDR")
        if d["RetencionesDR"]:
            rs = _el(imp, "pago20", "RetencionesDR")
            for x in d["RetencionesDR"]:
                _el(rs, "pago20", "RetencionDR", BaseDR=x["BaseDR"], ImpuestoDR=x["ImpuestoDR"],
                    TipoFactorDR=x["TipoFactorDR"], TasaOCuotaDR=x["TasaOCuotaDR"], ImporteDR=x["ImporteDR"])
        ts = _el(imp, "pago20", "TrasladosDR")
        for x in d["TrasladosDR"]:
            _el(ts, "pago20", "TrasladoDR", BaseDR=x["BaseDR"], ImpuestoDR=x["ImpuestoDR"],
                TipoFactorDR=x["TipoFactorDR"], TasaOCuotaDR=x["TasaOCuotaDR"], ImporteDR=x["ImporteDR"])
    imp_p = _el(pago, "pago20", "ImpuestosP")
    if pago_ans["RetencionesP"]:
        rs = _el(imp_p, "pago20", "RetencionesP")
        for x in pago_ans["RetencionesP"]:
            _el(rs, "pago20", "RetencionP", ImpuestoP=x["ImpuestoP"], ImporteP=x["ImporteP"])
    ts = _el(imp_p, "pago20", "TrasladosP")
    for x in pago_ans["TrasladosP"]:
        _el(ts, "pago20", "TrasladoP", BaseP=x["BaseP"], ImpuestoP=x["ImpuestoP"], TipoFactorP=x["TipoFactorP"],
            TasaOCuotaP=x["TasaOCuotaP"], ImporteP=x["ImporteP"])
    return pagos


def build_t9() -> tuple[str, dict[str, str]]:
    from .solver import t9_invoice_amounts

    iss, cus = S.T9_ISSUER, S.T9_CUSTOMER
    files: dict[str, str] = {}
    uuids = {}
    names = []
    for inv in S.T9_INVOICES:
        folio = f"{inv['Serie']}-{inv['Folio']}"
        uuids[folio] = S.synthetic_uuid(inv["label"])
        files[f"factura_{folio}.xml"] = cfdi_xml(
            uuid=uuids[folio], serie=inv["Serie"], folio=inv["Folio"], fecha=inv["Fecha"], emisor=iss,
            receptor=cus, tipo="I", metodo="PPD", forma="99", moneda=inv["Moneda"], tc=inv["TipoCambio"],
            lugar=iss["LugarExpedicion"], concepts=_t9_concepts(inv))
        names.append(folio)
    inv_a = S.T9_INVOICES[0]
    folio_a = f"{inv_a['Serie']}-{inv_a['Folio']}"
    saldo = t9_invoice_amounts(inv_a)["total"]
    prior_files = []
    for n, prior in enumerate(S.T9_PRIOR_PAYMENTS, start=1):
        alloc = [{"invoice": inv_a, "eq": Decimal(1), "parcialidad": n, "saldo_ant": saldo, "pagado": prior["monto"]}]
        ans = t9_pago(alloc, monto=prior["monto"], moneda="MXN", forma=prior["forma"], tc_p=Decimal(1))
        name = f"pago_{prior['Serie']}-{prior['Folio']}.xml"
        files[name] = cfdi_xml(
            uuid=S.synthetic_uuid(prior["label"]), serie=prior["Serie"], folio=prior["Folio"], fecha=prior["fecha"],
            emisor=iss, receptor={**cus, "UsoCFDI": "CP01"}, tipo="P", metodo=None, forma=None, moneda="XXX",
            tc=None, lugar=iss["LugarExpedicion"], concepts=[concept("Pago", "84111506", Decimal(0), unidad="ACT")],
            pagos=pagos_node_t9(ans, fecha=prior["fecha"], uuids=uuids), hora="13:00:00")
        prior_files.append(name)
        saldo -= prior["monto"]
    pay = S.T9_PAYMENT
    rates = ", ".join(f"{v} MXN per {k}" for k, v in pay["rates_mxn"].items())
    instruction = f"""Task T9: one payment in USD for invoices in three currencies.

You work for the issuer {iss['Nombre']} (RFC {iss['Rfc']}, persona física, RegimenFiscal {iss['RegimenFiscal']}), an
occupational-health physician. The issuer issued the three PPD invoices {', '.join(names)} in the input files to
{cus['Nombre']} (persona moral, RegimenFiscal 601), which withholds the taxes shown in each invoice. Invoice
{folio_a} has already received the payments documented in {' and '.join(prior_files)}; the other two have received none.

On {pay['fecha'].isoformat()} the customer transfers USD {fmt(pay['monto'])} (FormaDePagoP {pay['forma']}) with this
note: "{pay['note']}" No other payments exist. Exchange rates published in the DOF on {date.fromordinal(pay['fecha'].toordinal() - 1).isoformat()}, applicable to
this payment: {rates}.

Apply current rules and give the Pago node of the payment CFDI (Complemento de Pagos 2.0) for this payment, and its
Totales node.

{ANSWER_FORMAT}

{{"Pago": {{"FormaDePagoP": "...", "MonedaP": "...", "TipoCambioP": "...", "Monto": 0.00,
          "DoctoRelacionado": [
            {{"folio": "Serie-Folio of the invoice, e.g. H-0000", "MonedaDR": "...", "EquivalenciaDR": "...",
             "NumParcialidad": 1, "ImpSaldoAnt": 0.00, "ImpPagado": 0.00, "ImpSaldoInsoluto": 0.00, "ObjetoImpDR": "...",
             "TrasladosDR": [...], "RetencionesDR": [...]}},
            ...one entry per related invoice...],
          "TrasladosP": [...], "RetencionesP": [...]}},
 "Totales": {{"...": 0.00, "MontoTotalPagos": 0.00}}}}

Each tax list holds one JSON object per node of that kind (TrasladoDR, RetencionDR, TrasladoP, RetencionP), with the
standard's attribute names as keys and only the attributes that node carries (leave out or set to null any
attribute that must not exist). In Totales, give the fields of the Totales node that apply to this payment.

What is graded: FormaDePagoP, MonedaP, MonedaDR, NumParcialidad, ObjetoImpDR, ImpuestoDR/ImpuestoP and
TipoFactorDR/TipoFactorP exact; TipoCambioP and Monto numerically; EquivalenciaDR within 0.0000000001;
ImpSaldoAnt, ImpPagado and ImpSaldoInsoluto within 0.01 (an ImpPagado that differs from the reference only by
the rounding SAT's validator allows for payments in another currency is accepted, and the rest of the answer is
then graded against it). One DoctoRelacionado per related invoice, matched by folio. Within each, tax lines are
matched by impuesto, factor and rate: BaseDR within 0.000002, ImporteDR inside the SAT validator limits for the
reference base, attributes that must not exist absent or null. TrasladosP and RetencionesP lines matched the
same way, BaseP and ImporteP within 0.0001, attributes that must not exist absent or null. The number of DoctoRelacionado entries and of lines in every tax
list is checked; a missing entry or line fails its fields. Each Totales field given within 0.01; fields the
standard makes optional may be left out, but the ones it requires must be there. The task passes when every
graded field is correct.
"""
    return instruction, files


from .render_frontier import build_t8, build_t10, build_t11, build_t12  # noqa: E402

BUILDERS = {"T1": build_t1, "T2": build_t2, "T3": build_t3, "T4": build_t4, "T5": build_t5, "T6": build_t6,
            "T7": build_t7, "T8": build_t8, "T9": build_t9, "T10": build_t10, "T11": build_t11, "T12": build_t12}


def write_all(root: Path) -> None:
    for task, builder in BUILDERS.items():
        instruction, files = builder()
        task_dir = root / "tasks" / TASK_DIRS[task]
        input_dir = task_dir / "input"
        input_dir.mkdir(parents=True, exist_ok=True)
        for old in input_dir.iterdir():
            old.unlink()
        (task_dir / "instruction.txt").write_text(instruction, encoding="utf-8")
        for name, content in files.items():
            (input_dir / name).write_text(content, encoding="utf-8")
