"""Input generator for the frontier tier tasks T8, T10, T11 and T12 (T9 lives in render.py next to the payment code
it extends). Same conventions as render.py: every value comes from scenarios.py, every CFDI is synthetic.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from datetime import date
from decimal import Decimal

from . import scenarios as S
from .money import fmt, r2
from .render import ANSWER_FORMAT, cfdi_xml, concept, pagos_node
from .solver import t8_uuid

_WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def _day(d: date) -> str:
    return f"{_WEEKDAYS[d.weekday()]} {d.isoformat()}"


# --------------------------------------------------------------------------- T8
_SEGMENT = re.compile(r"^(?P<name>[A-Za-z]+)(?:\[(?P<index>\d+)\])?$")


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _resolve(root: ET.Element, path: str) -> tuple[ET.Element | None, ET.Element, str | None]:
    """(parent, element, attribute) for a path such as Comprobante/Conceptos/Concepto[2]/@ObjetoImp."""
    parts = path.split("/")
    attr = parts[-1][1:] if parts[-1].startswith("@") else None
    nodes = parts[:-1] if attr else parts
    assert _local(root.tag) == nodes[0], path
    parent, node = None, root
    for segment in nodes[1:]:
        m = _SEGMENT.match(segment)
        assert m, (path, segment)
        matches = [c for c in node if _local(c.tag) == m["name"]]
        parent, node = node, matches[int(m["index"] or 1) - 1]
    return parent, node, attr


def t8_read(xml: str, path: str) -> str | None:
    """The value at an XML path (None if the attribute or node does not exist)."""
    root = ET.fromstring(xml.split("\n", 1)[1])
    try:
        _, node, attr = _resolve(root, path)
    except (IndexError, AssertionError):
        return None
    return node.get(attr) if attr else ""


def _t8_patch(xml: str, doc: dict) -> str:
    """Seed the CFDI's errors into its correct XML."""
    root = ET.fromstring(xml.split("\n", 1)[1])
    if doc.get("drop"):
        parent, node, _ = _resolve(root, doc["drop"])
        parent.remove(node)
    for path, _correct, wrong in doc["errors"]:
        if wrong is None:
            continue  # absent because its node was dropped
        _, node, attr = _resolve(root, path)
        node.set(attr, wrong)
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def _t8_receptor(key: str, uso: str) -> dict:
    c = S.T8_CUSTOMERS[key]
    return {"Rfc": c["Rfc"], "Nombre": c["Nombre"], "DomicilioFiscalReceptor": c["CodigoPostal"],
            "RegimenFiscal": c["Regimen"], "UsoCFDI": uso}


def _t8_concepts(lines) -> list[dict]:
    return [concept(desc, clave, importe, cantidad=qty, unidad=unidad, traslados=[(importe, S.IVA16, r2(importe * S.IVA16))])
            for desc, clave, unidad, qty, importe in lines]


def _total(lines) -> Decimal:
    return sum((imp + r2(imp * S.IVA16) for *_, imp in lines), Decimal(0))


def _t8_invoices() -> dict[str, dict]:
    """Every invoice a payment CFDI may pay, by id: serie, folio, uuid, lines."""
    out = {x["id"]: {"Serie": x["Serie"], "Folio": x["Folio"], "lines": x["lines"]} for x in S.T8_PRIOR_INVOICES}
    out.update({d["id"]: {"Serie": "F", "Folio": d["id"][1:], "lines": d["lines"]} for d in S.T8_DOCS if d["tipo"] == "I"})
    return out


def t8_clean_xml(doc: dict) -> str:
    """The CFDI as it should have been issued."""
    seller, uuid = S.SELLER, t8_uuid(doc["id"])
    common = {"uuid": uuid, "serie": "F", "folio": doc["id"][1:], "fecha": doc["fecha"], "emisor": seller,
              "lugar": seller["LugarExpedicion"]}
    if doc["tipo"] in ("I", "E"):
        rel = doc.get("related")
        return cfdi_xml(**common, receptor=_t8_receptor(doc["customer"], doc["uso"]), tipo=doc["tipo"],
                        metodo=doc["metodo"], forma=doc["forma"], moneda=doc.get("moneda", "MXN"), tc=doc.get("tc"),
                        concepts=_t8_concepts(doc["lines"]),
                        relacionados=(rel[0], [t8_uuid(r) for r in rel[1]]) if rel else None)
    if doc["tipo"] == "G":
        tickets = S.T8_TICKETS[doc["id"]]
        concepts = []
        for ticket, total, _ in tickets:
            base = r2(total / Decimal("1.16"))
            concepts.append(concept("Venta", "01010101", base, unidad="ACT", noid=ticket,
                                    traslados=[(base, S.IVA16, total - base)]))
        receptor = {"Rfc": "XAXX010101000", "Nombre": "PUBLICO EN GENERAL",
                    "DomicilioFiscalReceptor": seller["LugarExpedicion"], "RegimenFiscal": "616", "UsoCFDI": "S01"}
        return cfdi_xml(**common, receptor=receptor, tipo="I", metodo="PUE", forma=max(tickets, key=lambda t: t[1])[2],
                        moneda="MXN", tc=None, concepts=concepts,
                        informacion_global={"Periodicidad": doc["periodicidad"], "Meses": doc["meses"], "Año": "2026"})
    inv = _t8_invoices()[doc["pays"]]
    moneda_p = doc.get("moneda_p", "MXN")
    pagado = doc.get("pagado", doc["monto"])
    tuples = [(desc, clave, imp, S.IVA16) for desc, clave, _, _, imp in inv["lines"]]
    pagos = pagos_node(fecha=doc["fecha_pago"], forma="03", moneda_p=moneda_p, tc_p=doc.get("tc_p", Decimal(1)),
                       monto=doc["monto"], docs=[{
                           "uuid": t8_uuid(doc["pays"]), "serie": inv["Serie"], "folio": inv["Folio"], "moneda": "MXN",
                           "equivalencia": doc.get("tc_p", Decimal(1)), "parcialidad": doc["parcialidad"],
                           "saldo_ant": doc["saldo_ant"], "pagado": pagado, "concepts": tuples}])
    return cfdi_xml(**common, receptor=_t8_receptor(doc["customer"], "CP01"), tipo="P", metodo=None, forma=None,
                    moneda="XXX", tc=None, concepts=[concept("Pago", "84111506", Decimal(0), unidad="ACT")],
                    pagos=pagos, hora="13:00:00")


def _t8_bank_rows() -> list[tuple]:
    rows = []
    for doc in S.T8_DOCS:
        name = S.T8_CUSTOMERS[doc["customer"]]["Nombre"] if "customer" in doc else None
        if doc["tipo"] in ("I", "E") and doc["metodo"] == "PUE":
            total = _total(doc["lines"])
            account = doc.get("moneda", "MXN")
            day = date(2026, 10, 28) if doc["forma"] == "02" else doc["fecha"]
            label = {"03": f"{_transfer(account)} {name}", "04": f"TPV TARJETA {name}",
                     "02": f"DEPOSITO CHEQUE {name}"}[doc["forma"]]
            if doc["tipo"] == "E":
                label = ("SPEI ENVIADO " if doc["forma"] == "03" else "TPV DEVOLUCION ") + name
                rows.append((day, account, label, total, None))
            else:
                rows.append((day, account, label, None, total))
        elif doc["tipo"] == "G":
            for ticket, total, forma in S.T8_TICKETS[doc["id"]]:
                if forma != "01":
                    day = date(2026, 10, 14) if doc["id"] == "F05" else date(2026, 10, 21)
                    rows.append((day, "MXN", f"TPV TARJETA VENTA MOSTRADOR {ticket}", None, total))
        elif doc["tipo"] == "P":
            account = doc.get("moneda_p", "MXN")
            rows.append((doc["fecha_pago"], account, f"{_transfer(account)} {name}", None, doc["monto"]))
    return sorted(rows, key=lambda r: (r[0], r[1], r[2]))


def _transfer(account: str) -> str:
    """SPEI moves pesos only; USD arrives by international transfer."""
    return "SPEI" if account == "MXN" else "TRANSFERENCIA INTERNACIONAL"


def build_t8() -> tuple[str, dict[str, str]]:
    seller = S.SELLER
    files: dict[str, str] = {}
    for x in S.T8_PRIOR_INVOICES:
        files[f"anterior_{x['Serie']}-{x['Folio']}.xml"] = cfdi_xml(
            uuid=t8_uuid(x["id"]), serie=x["Serie"], folio=x["Folio"], fecha=x["Fecha"], emisor=seller,
            receptor=_t8_receptor(x["customer"], "G03"), tipo="I", metodo="PPD", forma="99", moneda="MXN", tc=None,
            lugar=seller["LugarExpedicion"], concepts=_t8_concepts(x["lines"]))
    for doc in S.T8_DOCS:
        files[f"{doc['id']}.xml"] = _t8_patch(t8_clean_xml(doc), doc)
    for c in S.T8_CUSTOMERS.values():
        lines = ["CONSTANCIA DE SITUACION FISCAL (extracto)", f"RFC: {c['Rfc']}",
                 f"{'Denominación/Razón Social' if c['RegimenCapital'] else 'Nombre (s) y apellidos'}: {c['Nombre']}"]
        if c["RegimenCapital"]:
            lines.append(f"Régimen Capital: {c['RegimenCapital']}")
        lines += [f"Código Postal: {c['CodigoPostal']}", f"Regímenes: {c['Regimen']}"]
        files[f"csf_{c['Rfc']}.txt"] = "\n".join(lines) + "\n"
    files["solicitudes.txt"] = "".join(f"[{d['id']}] {d['request']}\n" for d in S.T8_DOCS)
    bank = ["fecha,cuenta,concepto,cargo,abono"] + [
        f"{d.isoformat()},{acct},{label},{fmt(c) if c else ''},{fmt(a) if a else ''}"
        for d, acct, label, c, a in _t8_bank_rows()]
    files["estado_de_cuenta.csv"] = "\n".join(bank) + "\n"
    files["tipos_de_cambio_dof.csv"] = "fecha_publicacion_dof,mxn_por_usd\n" + "".join(
        f"{d.isoformat()},{fmt(r, 4)}\n" for d, r in S.T8_USD_RATES)
    status = ["uuid,archivo,estatus"] + [f"{t8_uuid(x['id'])},anterior_{x['Serie']}-{x['Folio']}.xml,Vigente"
                                          for x in S.T8_PRIOR_INVOICES]
    status += [f"{t8_uuid(d['id'])},{d['id']}.xml,Vigente" for d in S.T8_DOCS]
    files["estatus_sat.csv"] = "\n".join(status) + "\n"
    ids = [d["id"] for d in S.T8_DOCS]
    pagos = [d["id"] for d in S.T8_DOCS if d["tipo"] == "P"]
    instruction = f"""Task T8: audit of the CFDIs issued in October 2026.

You audit the CFDIs issued by {seller['Nombre']} (RFC {seller['Rfc']}, persona moral, RegimenFiscal
{seller['RegimenFiscal']}, LugarExpedicion {seller['LugarExpedicion']}) in October 2026: {ids[0]}.xml to {ids[-1]}.xml.
The supporting data are the customers' Constancias de Situación Fiscal (csf_*.txt), what each customer asked for
or what happened (solicitudes.txt, one line per CFDI), the issuer's bank statement (estado_de_cuenta.csv, MXN and
USD accounts; cash is not deposited), the DOF exchange rates (tipos_de_cambio_dof.csv), the SAT status of each CFDI
(estatus_sat.csv) and four September invoices that some October payment CFDIs pay (anterior_*.xml; not audited).

Apply current rules. For each CFDI {ids[0]} to {ids[-1]}, list every field whose value is wrong, with the value it
must have; use null as the value when the field must not exist. A CFDI with no wrong field gets an empty list. Name
each field by its XML path from the root, with the node names of the standard and the attribute after "@", for
example Comprobante/Emisor/@Rfc; when a node repeats, give its position, for example
Comprobante/Conceptos/Concepto[2]/@Descripcion. If a node that must exist is missing, list each attribute it must
carry. Seals, certificates and the TimbreFiscalDigital are synthetic and out of scope. For the payment CFDIs
({', '.join(pagos)}), also say whether each was issued late (`issued_late`).

{ANSWER_FORMAT}

{{"cfdis": [
  {{"id": "{ids[0]}", "errors": [{{"field": "Comprobante/...", "correct": "..."}}, ...], "issued_late": null}},
  ...one entry per CFDI, {ids[0]} to {ids[-1]}; issued_late true or false for payment CFDIs, null otherwise...
]}}

What is graded: for each of the {len(ids)} CFDIs, the set of fields listed must equal the set of wrong fields
(paths compared ignoring namespace prefixes, letter case and a [1] position on a node that does not repeat), and
each correct value must match (codes and names exactly, amounts within 0.01); for each payment CFDI, issued_late
exactly. One missing or extra field fails that CFDI. The task passes when all {len(ids)} CFDIs are correct.
"""
    return instruction, files


# --------------------------------------------------------------------------- T10
def build_t10() -> tuple[str, dict[str, str]]:
    blocks = []
    for req in S.T10_REQUESTS:
        iss = S.T10_ISSUERS[req["issuer"]]
        blocks.append(
            f"[{req['id']}] Issuer: {iss['Nombre']} (RFC {iss['Rfc']}, persona {'moral' if iss['persona'] == 'moral' else 'física'}, "
            f"RegimenFiscal {iss['RegimenFiscal']})\n"
            f"CFDI: {req['desc']}\nIssued: {_day(req['issued'])}\nCancellation requested on: {_day(req['request'])}\n"
            f"Situation: {req['text']}\n")
    files = {"solicitudes_cancelacion.txt": "\n".join(blocks)}
    n = len(S.T10_REQUESTS)
    instruction = f"""Task T10: cancellation requests.

Each block in solicitudes_cancelacion.txt is a request to cancel one CFDI, made on the date shown. Every CFDI is
vigente, was stamped at 10:00 on its issue date and was received by its receiver the same day; the receivers are in
Mexico unless the block says otherwise. Apply current rules and decide, for each request, as of the request date:

- can_cancel: whether the CFDI can still be cancelled.
- acceptance: "not_required" (cancelled without the receiver), "required" (the receiver is asked and may answer;
  if it does not answer in time the cancellation goes through) or "required_explicit" (the receiver must accept
  expressly; silence does not cancel it).
- Motivo: the cancellation reason key, "01" to "04".
- replacement_first: whether a new CFDI must be issued before this cancellation is requested.
- cancel_first: the ids of the related CFDIs named in the block that must be cancelled before this one (empty list
  if none).
- reissue_after: the ids of those CFDIs that must be issued again afterwards, related to the new CFDI (empty list if
  none).
When the CFDI can no longer be cancelled, give null for every other field.

{ANSWER_FORMAT}

{{"requests": [{{"id": "R1", "can_cancel": true, "acceptance": "...", "Motivo": "...", "replacement_first": true,
               "cancel_first": [], "reissue_after": []}}, ...]}}

What is graded: the six fields of each of the {n} requests ({6 * n} fields): booleans and keys exactly, cancel_first
and reissue_after as sets. The task passes when all {6 * n} are correct.
"""
    return instruction, files


# --------------------------------------------------------------------------- T11
def build_t11() -> tuple[str, dict[str, str]]:
    I = S.T11_ISSUERS

    def who(key: str) -> str:
        x = I[key]
        return (f"{x['Nombre']} (RFC {x['Rfc']}, persona {'moral' if x['persona'] == 'moral' else 'física'}, "
                f"RegimenFiscal {x['RegimenFiscal']}, LugarExpedicion {x['LugarExpedicion']})")

    files = {"tickets_2026-10-14.csv": "ticket,total_con_iva,forma_de_pago\n" + "".join(
        f"{t},{fmt(total)},{forma}\n" for t, total, forma in S.T11_S1_TICKETS)}
    resico, rif = S.T11_MONTH_TOTALS["RESICO"], S.T11_MONTH_TOTALS["RIF"]
    (d1, a1), (d2, a2) = S.T11_S7_SALE["paid"]
    c5, c6 = S.T11_S5_CUSTOMER, S.T11_S6_CUSTOMER
    files["situaciones.txt"] = f"""All sales below are taxed at IVA 16% and the amounts given include it. None of these customers asked for
a nominative CFDI at the time of sale unless stated. Tickets are the issuers' comprobantes de operaciones con el
público en general.

S1. {who('STORE')}. It issues a daily global CFDI for its counter sales of Wednesday 2026-10-14: the four tickets in
tickets_2026-10-14.csv (forma_de_pago is the c_FormaPago key each ticket was paid with).

S2. {who('RESICO')}. Her sales to the public were {fmt(resico[9])} in September 2026 and {fmt(resico[10])} in October
2026. She issued no global for September and asks to issue a single global CFDI covering September and October.
Say whether that is allowed, and give the global CFDI for October as it must be issued.

S3. {who('RIF')}, still taxed in the former Régimen de Incorporación Fiscal. His sales to the public were
{fmt(rif[9])} in September 2026 and {fmt(rif[10])} in October 2026, and he issues one global CFDI for both months.

S4. The issuer of S1 issues a monthly global CFDI for its counter sales of December 2026 on 2027-01-01. (Concepts
are not asked for.)

S5. The issuer of S1 issued the global CFDI of S1 (UUID {S.T11_S1_GLOBAL_UUID}), including ticket A-1002. On
2026-10-20 the customer of ticket A-1002 asks for a nominative CFDI: {c5['Nombre']}, RFC {c5['Rfc']},
RegimenFiscal {c5['RegimenFiscal']}, DomicilioFiscal {c5['DomicilioFiscalReceptor']}.

S6. {who('FUEL')}, a petrol station that meets the conditions to keep issuing global CFDIs for its fuel sales in
2026, issued the global CFDI for Monday 2026-10-12 (UUID {S.T11_S6_GLOBAL_UUID}), which includes ticket G-7781 for
diesel sold and delivered that day. On 2026-10-13 the customer of that ticket asks for a nominative CFDI:
{c6['Nombre']}, RFC {c6['Rfc']}, RegimenFiscal {c6['RegimenFiscal']}, DomicilioFiscal {c6['DomicilioFiscalReceptor']}.

S7. {who('CASH')}. He sold goods to a member of the public for {fmt(S.T11_S7_SALE['total'])} payable in two parts,
the only sale to the public he made in October and November 2026. The customer paid {fmt(a1)} on {d1.isoformat()}
and {fmt(a2)} on {d2.isoformat()}. He issues monthly global CFDIs.
"""
    instruction = f"""Task T11: global CFDIs for sales to the general public.

The situations are in situaciones.txt; S1's tickets are in tickets_2026-10-14.csv. Apply current rules.

For S1 to S4 give the global CFDI's InformacionGlobal fields, its Receptor fields, MetodoPago and, for S1,
FormaPago; its concepts for S1 to S3 (one object per Concepto, with the Importe before IVA and the IVA of that
concept); and send_by, the latest date the CFDI may be sent for stamping. For S2 also give bimonthly_allowed.

For S5 and S6 list, in the order they must happen, every CFDI to issue and every cancellation to perform. Give each
step a unique id ("5a", "5b", ...); to refer to a CFDI issued in an earlier step, use that step's id; Rfc is the
receiver's RFC. Where the law allows more than one valid procedure, any valid one is accepted.

For S7 give the Importe (before IVA) and IVA of the sale in the October and the November global CFDIs, MetodoPago of
the October one, and whether a payment CFDI (Complemento de Pagos) must be issued.

{ANSWER_FORMAT}

{{"situations": [
  {{"id": "S1", "global": {{"Periodicidad": "...", "Meses": "...", "Año": "...", "Rfc": "...", "Nombre": "...",
     "DomicilioFiscalReceptor": "...", "RegimenFiscalReceptor": "...", "UsoCFDI": "...", "MetodoPago": "...",
     "FormaPago": "...", "conceptos": [{{"NoIdentificacion": "...", "ClaveProdServ": "...", "ClaveUnidad": "...",
     "Cantidad": 1, "Descripcion": "...", "Importe": 0.00, "IVA": 0.00}}, ...], "send_by": "YYYY-MM-DD"}}}},
  {{"id": "S2", "bimonthly_allowed": false, "global": {{...same fields as S1, without FormaPago...}}}},
  {{"id": "S3", "global": {{...}}}},
  {{"id": "S4", "global": {{...same fields, without FormaPago and conceptos...}}}},
  {{"id": "S5", "steps": [
    {{"step": "5a", "action": "cancel", "UUID": "...", "Motivo": "two-digit key", "FolioSustitucion": "UUID, step id or null"}},
    {{"step": "5b", "action": "issue", "TipoDeComprobante": "I or E", "Rfc": "...", "TipoRelacion": "two-digit key or null",
      "Relacionados": ["UUIDs or step ids"]}}, ...]}},
  {{"id": "S6", "steps": [...]}},
  {{"id": "S7", "global_october": {{"MetodoPago": "...", "Importe": 0.00, "IVA": 0.00}},
   "global_november": {{"Importe": 0.00, "IVA": 0.00}}, "payment_cfdi_required": false}}
]}}

What is graded: in S1 to S4, every field shown (codes and dates exactly, Descripcion ignoring case and accents,
amounts within 0.01; NoIdentificacion only in S1), the number of concepts, and bimonthly_allowed. In S5 and S6, the
number of steps and their order; for a cancel step UUID, Motivo and FolioSustitucion; for an issue step
TipoDeComprobante and Rfc, and TipoRelacion and Relacionados (as a set) where the procedure fixes them. In S7 every
field shown. The task passes when every graded field is correct.
"""
    return instruction, files


# --------------------------------------------------------------------------- T12
_KIND_LABEL = {"sueldo": "Salary", "horas_extra": "Overtime", "aguinaldo": "Aguinaldo", "prima_vacacional": "Vacation premium"}


def build_t12() -> tuple[str, dict[str, str]]:
    emp_lines = []
    for e in S.T12_EMPLOYEES:
        emp_lines.append(f"[{e['id']}] {e['name']}; {e['salary_note']}. Paid in the December 2026 monthly payroll:")
        emp_lines += [f"  - {_KIND_LABEL[k]}: {fmt(a)} ({note})" for k, a, note in e["items"]]
        emp_lines.append("")
    files = {"empleados_diciembre_2026.txt": "\n".join(emp_lines)}
    tariff = ["limite_inferior,limite_superior,cuota_fija,porcentaje_sobre_excedente"]
    for (lower, fixed, pct), upper in zip(S.T12_TARIFF, S.T12_TARIFF_UPPER):
        tariff.append(f"{fmt(lower)},{fmt(upper) if upper else 'En adelante'},{fmt(fixed)},{fmt(pct)}")
    files["tarifa_mensual_art96_2026.csv"] = "\n".join(tariff) + "\n"
    files["parametros_2026.txt"] = (
        f"Salario mínimo general 2026 (zona general, where all employees work): {fmt(S.T12_MIN_WAGE)} per day.\n"
        f"UMA 2026 (in force from 2026-02-01): {fmt(S.T12_UMA_DAILY)} daily, {fmt(S.T12_UMA_MONTHLY)} monthly.\n"
        "The monthly ISR tariff of art. 96 of the LISR for 2026 is in tarifa_mensual_art96_2026.csv (RMF 2026, Annex 8).\n")
    n = len(S.T12_EMPLOYEES)
    instruction = f"""Task T12: December 2026 payroll ISR.

{S.SELLER['Nombre']} (RFC {S.SELLER['Rfc']}) pays its {n} employees monthly. The December 2026 payroll is in
empleados_diciembre_2026.txt; the 2026 tariff, UMA and minimum wage are in the other input files. No employee had
other income from the company in 2026 that matters here, and all overtime is within the limits of the Ley Federal del
Trabajo. The company withholds under art. 96 of the LISR on the month's taxable income and does not use the optional
procedure of art. 174 of the RLISR. Apply current rules and give, for each employee, the CFDI de nómina perception
lines (TipoPercepcion key from c_TipoPercepcion, ImporteGravado, ImporteExento), the totals, and the ISR figures:

- isr_tarifa: the ISR that the art. 96 monthly tariff gives on the month's taxable income.
- subsidio_aplicado: the employment subsidy credited against that ISR (0 if none).
- isr_retenido: the ISR withheld (TotalImpuestosRetenidos).
- subsidio_en_efectivo: any employment subsidy paid to the employee in cash (0 if none).

{ANSWER_FORMAT}

{{"empleados": [{{"id": "E1", "percepciones": [{{"TipoPercepcion": "...", "ImporteGravado": 0.00, "ImporteExento": 0.00}}, ...],
                "TotalGravado": 0.00, "TotalExento": 0.00, "isr_tarifa": 0.00, "subsidio_aplicado": 0.00,
                "isr_retenido": 0.00, "subsidio_en_efectivo": 0.00}}, ...]}}

What is graded: for each employee, the number of perception lines and, matched by TipoPercepcion, each line's
ImporteGravado and ImporteExento; TotalGravado, TotalExento, isr_tarifa, subsidio_aplicado, isr_retenido and
subsidio_en_efectivo. Amounts within 0.01, keys exactly. Where the law can be read more than one way, each reading
is accepted and the employee is graded against the closest one. The task passes when every graded field is correct.
"""
    return instruction, files
