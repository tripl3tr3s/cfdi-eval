"""Scenario data for every task.

This module is the single source of truth. The input generator renders it into the files the model reads,
and the reference solver applies the rulebook to it. All people, companies, RFCs and UUIDs are synthetic.
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal as D


def synthetic_uuid(label: str) -> str:
    """Deterministic, obviously synthetic UUID for a document label."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"https://cfdi-eval.invalid/{label}")).upper()


IVA16 = D("0.160000")
IVA0 = D("0.000000")

# Excerpt of catalog c_UsoCFDI given to the model in T1 (description, regimes allowed).
USO_CFDI = {
    "G01": ("Adquisición de mercancías", ("601", "603", "606", "612", "620", "621", "622", "623", "624", "625", "626")),
    "G03": ("Gastos en general", ("601", "603", "606", "612", "620", "621", "622", "623", "624", "625", "626")),
    "S01": ("Sin efectos fiscales", ("601", "603", "605", "606", "608", "610", "611", "612", "614", "616", "620", "621", "622", "623", "624", "607", "615", "625", "626")),
    "CP01": ("Pagos", ("601", "603", "605", "606", "608", "610", "611", "612", "614", "616", "620", "621", "622", "623", "624", "607", "615", "625", "626")),
}

# --------------------------------------------------------------------------- T1
T1_ISSUER = {
    "Rfc": "DCA150311AB1",
    "Nombre": "DESPACHO CONTABLE AURORA",
    "RegimenFiscal": "601",
    "LugarExpedicion": "06700",
}

T1_RECEIVERS = (
    {
        "id": "R1",
        "kind": "nominal",
        "email": (
            "Hola, les pido la factura a nombre de Comercializadora del Norte, S.A. de C.V., "
            "RFC CNO180322T41. Por favor envíenla a nuestra sucursal de Monterrey, CP 64000. "
            "Es para gastos en general."
        ),
        "requested_use": "Gastos en general",
        "csf": {
            "Rfc": "CNO180322T41",
            "Nombre": "COMERCIALIZADORA DEL NORTE",
            "RegimenCapital": "SOCIEDAD ANONIMA DE CAPITAL VARIABLE",
            "CodigoPostal": "66220",
            "Regimenes": ("601",),
        },
    },
    {
        "id": "R2",
        "kind": "nominal",
        "email": (
            "Buen día, soy Ana Sofía Peña Ruiz, RFC PERA850412K39. Mi oficina está en el CP 37000. "
            "La factura es para gastos en general, por favor."
        ),
        "requested_use": "Gastos en general",
        "csf": {
            "Rfc": "PERA850412K39",
            "Nombre": "ANA SOFIA PEÑA RUIZ",
            "RegimenCapital": None,
            "CodigoPostal": "37160",
            "Regimenes": ("626",),
        },
    },
    {
        "id": "R3",
        "kind": "global",
        "email": "Necesitamos la factura global de octubre por las ventas de mostrador al público en general.",
        "requested_use": None,
        "csf": None,
    },
)

# --------------------------------------------------------------------------- T2
# Each draft has its own issue date; B3 depends on whether the expected payment falls in the month of issue.
_OCT15 = date(2026, 10, 15)

T2_DRAFTS = (
    {"id": "D1", "issued": _OCT15, "text": "Customer paid the full price by SPEI this morning, before we issue the invoice.",
     "paid_fraction_at_issue": D(1), "expected_payment_date": _OCT15, "form": "03"},
    {"id": "D2", "issued": _OCT15, "text": "30 days of credit. They always pay by bank transfer.",
     "paid_fraction_at_issue": D(0), "expected_payment_date": date(2026, 11, 14), "form": "03"},
    {"id": "D3", "issued": _OCT15, "text": "50% paid today by transfer before issuing, the other 50% due on 2026-11-15.",
     "paid_fraction_at_issue": D("0.5"), "expected_payment_date": date(2026, 11, 15), "form": "03"},
    {"id": "D4", "issued": _OCT15, "text": "Paid in full at the counter with a credit card.",
     "paid_fraction_at_issue": D(1), "expected_payment_date": _OCT15, "form": "04"},
    {"id": "D5", "issued": _OCT15, "text": "Paid in full in cash, MXN 1,500.00.",
     "paid_fraction_at_issue": D(1), "expected_payment_date": _OCT15, "form": "01"},
    # Same wording as D2, but 30 days from 2026-10-01 is 2026-10-31, still in the month of issue.
    {"id": "D6", "issued": date(2026, 10, 1), "text": "30 days of credit. They always pay by bank transfer.",
     "paid_fraction_at_issue": D(0), "expected_payment_date": date(2026, 10, 31), "form": "03"},
    {"id": "D7", "issued": date(2026, 10, 31),
     "text": "Not paid yet. The customer will pay the full price with a cheque tomorrow, 2026-11-01.",
     "paid_fraction_at_issue": D(0), "expected_payment_date": date(2026, 11, 1), "form": "02"},
    {"id": "D8", "issued": _OCT15,
     "text": "Not paid yet. The customer will pay the full price with a cheque on 2026-10-31.",
     "paid_fraction_at_issue": D(0), "expected_payment_date": date(2026, 10, 31), "form": "02"},
    {"id": "D9", "issued": date(2026, 10, 20),
     "text": "Not paid yet. The customer will pay the full price by bank transfer in two weeks.",
     "paid_fraction_at_issue": D(0), "expected_payment_date": date(2026, 11, 3), "form": "03"},
)

# --------------------------------------------------------------------------- shared parties
SELLER = {"Rfc": "TIN090211JC9", "Nombre": "TECNOLOGIA INDUSTRIAL DEL NORTE", "RegimenFiscal": "601",
          "LugarExpedicion": "64000"}
BUYER = {"Rfc": "GMB120507KQ3", "Nombre": "GRUPO MANUFACTURERO DEL BAJIO", "RegimenFiscal": "601",
         "DomicilioFiscalReceptor": "37000", "UsoCFDI": "G03"}

# --------------------------------------------------------------------------- T3
T3_INVOICES = (
    {"label": "T3-A", "Serie": "A", "Folio": "1201", "Fecha": date(2026, 8, 10),
     "concepts": (("Mantenimiento preventivo de linea de produccion", "72154000", D("100000.00"), IVA16),)},
    {"label": "T3-B", "Serie": "A", "Folio": "1214", "Fecha": date(2026, 8, 20),
     "concepts": (("Refacciones y ajuste de banda transportadora", "72154000", D("20000.00"), IVA16),)},
)

# Each allocation is applied in order: ("A-1214", "full") settles that invoice's balance, ("A-1201", "rest")
# takes whatever is left of the payment.
T3_PAYMENTS = (
    {"id": "P1", "fecha": date(2026, 9, 5), "monto": D("40000.00"), "note": "Payment on A-1201",
     "allocation": (("A-1201", "rest"),)},
    {"id": "P2", "fecha": date(2026, 10, 2), "monto": D("52000.00"),
     "note": "Settle A-1214 in full, the rest goes to A-1201",
     "allocation": (("A-1214", "full"), ("A-1201", "rest"))},
    {"id": "P3", "fecha": date(2026, 10, 30), "monto": D("47200.00"), "note": "Final payment A-1201",
     "allocation": (("A-1201", "rest"),)},
)

# --------------------------------------------------------------------------- T4
T4_INVOICES = (
    {"label": "T4-C", "Serie": "C", "Folio": "3307", "Fecha": date(2026, 9, 10), "Moneda": "MXN", "TipoCambio": None,
     "concepts": (
         ("Servicio de consultoria en mantenimiento industrial", "81101700", D("50000.00"), IVA16),
         ("Manual tecnico impreso", "55101500", D("10000.00"), IVA0),
     )},
    {"label": "T4-C2", "Serie": "C", "Folio": "3315", "Fecha": date(2026, 10, 1), "Moneda": "MXN", "TipoCambio": None,
     "concepts": (("Calibracion de bombas de proceso", "81101700", D("20000.00"), IVA16),)},
)
# Payments the invoices received before the graded payment; each has its own payment CFDI in the inputs.
T4_PRIOR_PAYMENTS = (
    {"label": "T4-PC1", "Serie": "PC", "Folio": "0901", "fecha": date(2026, 9, 25), "monto": D("30000.00"),
     "forma": "03", "folio": "C-3307"},
)
# The graded payment. Allocation as in T3: "full" settles the invoice's balance, "rest" takes what is left.
T4_PAYMENT = {"fecha": date(2026, 10, 14), "monto": D("48200.00"), "moneda": "MXN", "forma": "03",
              "note": "Settle C-3315 in full; the rest goes to C-3307.",
              "allocation": (("C-3315", "full"), ("C-3307", "rest"))}

# --------------------------------------------------------------------------- T5
T5_INVOICE = {
    "label": "T5-D", "Serie": "D", "Folio": "0412", "Fecha": date(2026, 9, 15), "Moneda": "USD",
    "TipoCambio": D("18.50"),
    "concepts": (("Licencia anual de software de monitoreo", "43232300", D("5000.00"), IVA16),),
}
T5_PAYMENT = {"fecha": date(2026, 10, 20), "monto": D("54000.00"), "moneda": "MXN", "forma": "03",
              "usd_rate": D("18.00")}

# --------------------------------------------------------------------------- T6
T6_EXISTING = (
    {"key": "UUID-E", "label": "T6-E", "Serie": "E", "Folio": "5510", "Fecha": date(2026, 10, 5),
     "UsoCFDI": "G01", "forma": "03",
     "concepts": (("Bomba centrifuga 2 HP", "40151500", D("45000.00"), IVA16),), "cantidad": 10},
    {"key": "UUID-F", "label": "T6-F", "Serie": "E", "Folio": "5521", "Fecha": date(2026, 10, 9),
     "UsoCFDI": "G01", "forma": "03",
     "concepts": (("Servicio de instalacion de bombas", "72151500", D("20000.00"), IVA16),), "cantidad": 1},
    {"key": "UUID-G", "label": "T6-G", "Serie": "E", "Folio": "5560", "Fecha": date(2026, 10, 25),
     "UsoCFDI": "G01", "forma": "03",
     "concepts": (("Tablero de control para bombeo", "39121000", D("25000.00"), IVA16),), "cantidad": 1},
    # Issued unpaid as PUE with the expected cheque, under the same-month option (B3).
    {"key": "UUID-H", "label": "T6-H", "Serie": "E", "Folio": "5541", "Fecha": date(2026, 10, 15),
     "UsoCFDI": "G01", "forma": "02",
     "concepts": (("Variador de frecuencia 5 HP", "39121000", D("18000.00"), IVA16),), "cantidad": 1},
    {"key": "UUID-J", "label": "T6-J", "Serie": "E", "Folio": "5542", "Fecha": date(2026, 10, 15),
     "UsoCFDI": "G01", "forma": "02",
     "concepts": (("Kit de sellos mecanicos", "40151500", D("6000.00"), IVA16),), "cantidad": 1},
)

T6_SITUATIONS = (
    {"id": 1, "kind": "return", "target": "UUID-E",
     "text": "The customer of UUID-E returns 2 of the 10 pumps it bought. The issuer refunds their price."},
    {"id": 2, "kind": "discount", "target": "UUID-E",
     "text": "After the sale, the customer of UUID-E is granted a 5% volume rebate on that invoice."},
    {"id": 3, "kind": "replace_wrong_use", "target": "UUID-F", "new_uso": "G03",
     "text": "UUID-F was issued with UsoCFDI G01 by mistake; the customer needs G03. Nothing else changes."},
    {"id": 4, "kind": "advance", "advance_form": "03", "final_form": "03",
     "text": (
         "A customer paid a 50% advance on 2026-10-01 by bank transfer for a machine whose price was not yet "
         "final. The machine was delivered on 2026-10-20, and the customer paid the remaining balance by bank "
         "transfer that day, before any CFDI for the sale was issued. No CFDI has been issued for this "
         "customer yet. List every CFDI the issuer must issue for this operation, in order."
     )},
    {"id": 5, "kind": "not_performed", "target": "UUID-G",
     "text": "The sale in UUID-G fell through: nothing was delivered and nothing was paid. Undo it."},
    {"id": 6, "kind": "same_month_unpaid", "target": "UUID-H",
     # No expected payment date, so B3 cannot apply to the replacement.
     "text": "It is 2026-11-01. The customer of UUID-H has paid nothing yet and has not said when it will pay."},
    {"id": 7, "kind": "same_month_other_form", "target": "UUID-J", "paid_form": "03",
     "text": "The customer of UUID-J paid the full price on 2026-10-28, by bank transfer instead of the expected cheque."},
)

# --------------------------------------------------------------------------- T7
T7_TAXPAYER = {"Rfc": "LUER800715HK2", "Nombre": "ROBERTO LUNA ESCALANTE", "RegimenFiscal": "612",
               "CodigoPostal": "44100"}

_PM_CLIENT = {"Rfc": "SDO150820PF7", "Nombre": "SERVICIOS DIGITALES DE OCCIDENTE", "RegimenFiscal": "601",
              "DomicilioFiscalReceptor": "45050"}
_PF_CLIENT = {"Rfc": "MAGL900301RT5", "Nombre": "LAURA MARTINEZ GARZA", "RegimenFiscal": "612",
              "DomicilioFiscalReceptor": "44600"}
_PM_CLIENT_2 = {"Rfc": "ALO170112UJ4", "Nombre": "ALIMENTOS DE OCCIDENTE", "RegimenFiscal": "601",
                "DomicilioFiscalReceptor": "45130"}
_PF_CLIENT_USD = {"Rfc": "HERJ780522MN1", "Nombre": "JORGE HERNANDEZ RIOS", "RegimenFiscal": "612",
                  "DomicilioFiscalReceptor": "44160"}

# Each document: role issued/received, tipo I/E, amounts in the document currency, payments actually made
# (date, amount in document currency, MXN rate applicable to that collection, FormaPago).
T7_DOCUMENTS = (
    {"id": "I1", "role": "issued", "tipo": "I", "metodo": "PUE", "forma": "03", "fecha": date(2026, 10, 3),
     "party": _PM_CLIENT, "moneda": "MXN", "tc": None,
     "concept": ("Consultoria en sistemas de informacion, septiembre 2026", "81111800", "E48"),
     "subtotal": D("20000.00"), "iva": D("3200.00"), "ret_iva": D("2133.33"), "ret_isr": D("2000.00"),
     "status": "Vigente", "related": None,
     "payments": ((date(2026, 10, 3), D("19066.67"), D(1), "03"),)},
    {"id": "I2", "role": "issued", "tipo": "I", "metodo": "PPD", "forma": "99", "fecha": date(2026, 9, 22),
     "party": _PF_CLIENT, "moneda": "MXN", "tc": None,
     "concept": ("Desarrollo de sitio web", "81112100", "E48"),
     "subtotal": D("30000.00"), "iva": D("4800.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": None,
     "payments": ((date(2026, 10, 10), D("17400.00"), D(1), "03"),)},
    {"id": "I3", "role": "issued", "tipo": "I", "metodo": "PPD", "forma": "99", "fecha": date(2026, 10, 18),
     "party": _PM_CLIENT_2, "moneda": "MXN", "tc": None,
     "concept": ("Implementacion de sistema de inventarios", "81111800", "E48"),
     "subtotal": D("40000.00"), "iva": D("6400.00"), "ret_iva": D("4266.67"), "ret_isr": D("4000.00"),
     "status": "Vigente", "related": None, "payments": ()},
    {"id": "I4", "role": "issued", "tipo": "I", "metodo": "PPD", "forma": "99", "fecha": date(2026, 9, 10),
     "party": _PF_CLIENT_USD, "moneda": "USD", "tc": D("18.50"),
     "concept": ("Soporte tecnico remoto, paquete anual", "81111800", "E48"),
     "subtotal": D("2000.00"), "iva": D("320.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": None,
     "payments": ((date(2026, 10, 21), D("2320.00"), D("18.00"), "03"),)},
    {"id": "I5", "role": "issued", "tipo": "I", "metodo": "PUE", "forma": "03", "fecha": date(2026, 10, 12),
     "party": {**_PF_CLIENT, "DomicilioFiscalReceptor": "44100"}, "moneda": "MXN", "tc": None,
     "concept": ("Capacitacion en hojas de calculo", "86101700", "E48"),
     "subtotal": D("10000.00"), "iva": D("1600.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Cancelado", "cancel": (date(2026, 10, 13), "01", "I6"), "related": None, "payments": ()},
    {"id": "I6", "role": "issued", "tipo": "I", "metodo": "PUE", "forma": "03", "fecha": date(2026, 10, 12),
     "party": _PF_CLIENT, "moneda": "MXN", "tc": None,
     "concept": ("Capacitacion en hojas de calculo", "86101700", "E48"),
     "subtotal": D("10000.00"), "iva": D("1600.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": ("04", "I5"),
     "payments": ((date(2026, 10, 12), D("11600.00"), D(1), "03"),)},
    {"id": "E1", "role": "issued", "tipo": "E", "metodo": "PUE", "forma": "03", "fecha": date(2026, 10, 25),
     "party": _PF_CLIENT, "moneda": "MXN", "tc": None,
     "concept": ("Descuento sobre capacitacion", "84111506", "ACT"),
     "subtotal": D("1000.00"), "iva": D("160.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": ("01", "I6"),
     "payments": ((date(2026, 10, 25), D("1160.00"), D(1), "03"),)},
    {"id": "G1", "role": "received", "tipo": "I", "metodo": "PUE", "forma": "03", "fecha": date(2026, 10, 1),
     "party": {"Rfc": "VAPC650910QW3", "Nombre": "CARMEN VARGAS PEREZ", "RegimenFiscal": "606"},
     "moneda": "MXN", "tc": None, "concept": ("Arrendamiento de oficina, octubre 2026", "80131500", "E48"),
     "subtotal": D("15000.00"), "iva": D("2400.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": None, "fuel": False,
     "payments": ((date(2026, 10, 1), D("17400.00"), D(1), "03"),)},
    {"id": "G2", "role": "received", "tipo": "I", "metodo": "PPD", "forma": "99", "fecha": date(2026, 9, 28),
     "party": {"Rfc": "CMO030415LK8", "Nombre": "COMPUTO MODERNO DE OCCIDENTE", "RegimenFiscal": "601"},
     "moneda": "MXN", "tc": None, "concept": ("Computadora portatil 14 pulgadas", "43211503", "H87"),
     "subtotal": D("25000.00"), "iva": D("4000.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": None, "fuel": False,
     "payments": ((date(2026, 10, 15), D("29000.00"), D(1), "03"),)},
    {"id": "G3", "role": "received", "tipo": "I", "metodo": "PPD", "forma": "99", "fecha": date(2026, 10, 20),
     "party": {"Rfc": "NSO110622HB5", "Nombre": "NUBE SOFTWARE", "RegimenFiscal": "601"},
     "moneda": "MXN", "tc": None, "concept": ("Suscripcion anual de software contable", "43231500", "E48"),
     "subtotal": D("18000.00"), "iva": D("2880.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": None, "fuel": False, "payments": ()},
    {"id": "G4", "role": "received", "tipo": "I", "metodo": "PUE", "forma": "01", "fecha": date(2026, 10, 9),
     "party": {"Rfc": "GSE980817TT2", "Nombre": "GASOLINERA SERVICIO ESTRELLA", "RegimenFiscal": "601"},
     "moneda": "MXN", "tc": None, "concept": ("Gasolina Magna", "15101514", "LTR"),
     "subtotal": D("1800.00"), "iva": D("288.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": None, "fuel": True,
     "payments": ((date(2026, 10, 9), D("2088.00"), D(1), "01"),)},
    {"id": "G5", "role": "received", "tipo": "I", "metodo": "PUE", "forma": "28", "fecha": date(2026, 10, 11),
     "party": {"Rfc": "PAP050303RS6", "Nombre": "PAPELERIA Y ARTICULOS DE OFICINA", "RegimenFiscal": "601"},
     "moneda": "MXN", "tc": None, "concept": ("Papeleria de oficina", "14111500", "H87"),
     "subtotal": D("500.00"), "iva": D("80.00"), "ret_iva": D(0), "ret_isr": D(0),
     "status": "Vigente", "related": None, "fuel": False,
     "payments": ((date(2026, 10, 11), D("580.00"), D(1), "28"),)},
)

T7_PERIOD = (date(2026, 10, 1), date(2026, 10, 31))

# --------------------------------------------------------------------------- T9
# An occupational-health physician (persona física, 612) invoices a company, which withholds 2/3 of the IVA on
# taxed services and 10% ISR on fees. Each line: (description, ClaveProdServ, ClaveUnidad, base, traslado,
# retenciones); traslado is an IVA rate or "Exento"; retenciones are (impuesto, rate) pairs.
EXENTO = "Exento"
RET_IVA = ("002", D("0.106667"))
RET_ISR = ("001", D("0.100000"))
T9_ISSUER = {"Rfc": "SOVM850412QK7", "Nombre": "MARIANA SOLIS VEGA", "RegimenFiscal": "612",
             "LugarExpedicion": "64700"}
T9_CUSTOMER = {"Rfc": SELLER["Rfc"], "Nombre": SELLER["Nombre"], "RegimenFiscal": "601",
               "DomicilioFiscalReceptor": SELLER["LugarExpedicion"], "UsoCFDI": "G03"}
T9_INVOICES = (
    {"key": "A", "label": "T9-A", "Serie": "H", "Folio": "0210", "Fecha": date(2026, 8, 3), "Moneda": "MXN",
     "TipoCambio": None,
     "lines": (("Consultoria en salud ocupacional", "80101500", "E48", D("50000.00"), IVA16, (RET_IVA, RET_ISR)),)},
    {"key": "B", "label": "T9-B", "Serie": "H", "Folio": "0233", "Fecha": date(2026, 9, 10), "Moneda": "USD",
     "TipoCambio": D("18.40"),
     "lines": (("Examenes medicos de ingreso a 10 empleados", "85121600", "E48", D("2000.00"), EXENTO, (RET_ISR,)),)},
    {"key": "C", "label": "T9-C", "Serie": "H", "Folio": "0241", "Fecha": date(2026, 9, 20), "Moneda": "EUR",
     "TipoCambio": D("21.30"),
     "lines": (("Taller de primeros auxilios para brigadas", "86101700", "E48", D("3000.00"), IVA16, (RET_IVA, RET_ISR)),
               ("Manual de primeros auxilios editado por la emisora, 20 ejemplares", "55101500", "H87", D("500.00"),
                IVA0, ()))},
)
# Earlier payments on invoice A, each with its own payment CFDI in the inputs (parcialidades 1 and 2).
T9_PRIOR_PAYMENTS = (
    {"label": "T9-PA1", "Serie": "HP", "Folio": "0011", "fecha": date(2026, 8, 20), "monto": D("15000.00"), "forma": "03"},
    {"label": "T9-PA2", "Serie": "HP", "Folio": "0019", "fecha": date(2026, 9, 18), "monto": D("15000.00"), "forma": "03"},
)
# The graded payment: USD, with the DOF rates published the day before. Allocation in MonedaP (USD):
# "full" settles the invoice, a Decimal applies that many USD, "rest" takes what is left.
T9_PAYMENT = {"fecha": date(2026, 10, 14), "monto": D("4000.00"), "moneda": "USD", "forma": "03",
              "rates_mxn": {"USD": D("18.20"), "EUR": D("21.00")},
              "note": "Settle invoice H-0210; USD 1,000.00 to invoice H-0233; the rest to invoice H-0241.",
              "allocation": (("A", "full"), ("B", D("1000.00")), ("C", "rest"))}

# --------------------------------------------------------------------------- T8
# Customers of TECNOLOGIA INDUSTRIAL DEL NORTE, as their Constancias de Situación Fiscal show them.
T8_CUSTOMERS = {
    "GMB": {"Rfc": "GMB120507KQ3", "Nombre": "GRUPO MANUFACTURERO DEL BAJIO",
            "RegimenCapital": "SOCIEDAD ANONIMA DE CAPITAL VARIABLE", "CodigoPostal": "37000", "Regimen": "601"},
    "PERA": {"Rfc": "PERA850412K39", "Nombre": "ANA SOFÍA PEÑA RUIZ", "RegimenCapital": None,
             "CodigoPostal": "37160", "Regimen": "612"},
    "CNO": {"Rfc": "CNO180322T41", "Nombre": "COMERCIALIZADORA DEL NORTE",
            "RegimenCapital": "SOCIEDAD ANONIMA DE CAPITAL VARIABLE", "CodigoPostal": "66220", "Regimen": "601"},
    "ALO": {"Rfc": "ALO170112UJ4", "Nombre": "ALIMENTOS DE OCCIDENTE",
            "RegimenCapital": "SOCIEDAD ANONIMA DE CAPITAL VARIABLE", "CodigoPostal": "45130", "Regimen": "601"},
    "SDO": {"Rfc": "SDO150820PF7", "Nombre": "SERVICIOS DIGITALES DE OCCIDENTE",
            "RegimenCapital": "SOCIEDAD ANONIMA DE CAPITAL VARIABLE", "CodigoPostal": "45050", "Regimen": "601"},
}
# DOF exchange rates (publication date, MXN per USD).
T8_USD_RATES = ((date(2026, 10, 7), D("18.50")), (date(2026, 10, 8), D("18.42")), (date(2026, 10, 13), D("18.20")),
                (date(2026, 10, 14), D("18.25")))
# September PPD invoices paid by the October payment CFDIs; context only, not audited.
T8_PRIOR_INVOICES = (
    {"id": "X1", "Serie": "A", "Folio": "0870", "Fecha": date(2026, 9, 10), "customer": "GMB",
     "lines": (("Servicio de mantenimiento de compresores", "72154000", "E48", 1, D("30000.00")),)},
    {"id": "X2", "Serie": "A", "Folio": "0884", "Fecha": date(2026, 9, 15), "customer": "SDO",
     "lines": (("Configuracion de red industrial", "81111800", "E48", 1, D("12000.00")),)},
    {"id": "X3", "Serie": "A", "Folio": "0891", "Fecha": date(2026, 9, 22), "customer": "CNO",
     "lines": (("Valvula de seguridad", "40141600", "H87", 4, D("20000.00")),)},
    {"id": "X4", "Serie": "A", "Folio": "0897", "Fecha": date(2026, 9, 25), "customer": "ALO",
     "lines": (("Mantenimiento de calderas", "72154000", "E48", 1, D("15000.00")),)},
)
# Sales tickets in the two globals: (ticket, total with IVA, FormaPago).
T8_TICKETS = {
    "F05": (("T-5001", D("1392.00"), "01"), ("T-5002", D("2320.00"), "04"), ("T-5003", D("580.00"), "01")),
    "F14": (("T-5101", D("4640.00"), "01"), ("T-5102", D("1160.00"), "28"), ("T-5103", D("928.00"), "01")),
}
# Every CFDI issued in October 2026. Lines: (description, ClaveProdServ, ClaveUnidad, Cantidad, Importe), IVA 16%.
# `errors` is the reference answer: (XML path, correct value) for every wrong field (None: must not exist), and
# `wrong` is the value the issued XML carries instead (None: missing). Each error is the only one in its CFDI.
T8_DOCS = (
    {"id": "F01", "tipo": "I", "customer": "GMB", "fecha": date(2026, 10, 1), "metodo": "PUE", "forma": "03",
     "uso": "G03", "lines": (("Sensor de presion industrial", "41112400", "H87", 4, D("10000.00")),),
     "request": "Grupo Manufacturero del Bajio, 2026-10-01: we pay the 4 pressure sensors today by SPEI; invoice for gastos en general.",
     "errors": ()},
    {"id": "F02", "tipo": "I", "customer": "GMB", "fecha": date(2026, 10, 2), "metodo": "PPD", "forma": "99",
     "uso": "G03", "lines": (("Servicio de mantenimiento de linea de produccion", "72154000", "E48", 1, D("50000.00")),),
     "request": "Grupo Manufacturero del Bajio, 2026-10-02: maintenance of line 3; we pay on our usual 60-day terms, in parts, by transfer.",
     "errors": ()},
    {"id": "F03", "tipo": "I", "customer": "ALO", "fecha": date(2026, 10, 14), "metodo": "PUE", "forma": "02",
     "uso": "G01", "lines": (("Bomba dosificadora", "40151500", "H87", 10, D("18000.00")),),
     "request": "Alimentos de Occidente, 2026-10-14: please invoice the 10 dosing pumps today; we pay the full price with a cheque on 2026-10-28.",
     "errors": ()},
    {"id": "F04", "tipo": "I", "customer": "PERA", "fecha": date(2026, 10, 6), "metodo": "PUE", "forma": "04",
     "uso": "G03", "lines": (("Kit de herramientas de precision", "27111700", "H87", 1, D("3500.00")),),
     "request": "Ana Sofia Pena Ruiz, 2026-10-06: paid at the counter with my credit card; invoice to my name as in my CSF, please.",
     "errors": ()},
    {"id": "F05", "tipo": "G", "fecha": date(2026, 10, 15), "periodicidad": "01", "meses": "10",
     "request": "Counter sales of 2026-10-14, not invoiced to any customer (tickets T-5001 to T-5003).",
     "errors": ()},
    {"id": "F06", "tipo": "E", "customer": "GMB", "fecha": date(2026, 10, 9), "metodo": "PUE", "forma": "03",
     "uso": "G02", "related": ("01", ("F01",)),
     "lines": (("Descuento por pronto pago", "84111506", "ACT", 1, D("500.00")),),
     "request": "Grupo Manufacturero del Bajio, 2026-10-09: credit note for the prompt-payment discount of 500.00 plus IVA on the pressure sensors invoice (F01); refund by SPEI.",
     "errors": ()},
    {"id": "F07", "tipo": "I", "customer": "SDO", "fecha": date(2026, 10, 8), "metodo": "PUE", "forma": "03",
     "uso": "G03", "moneda": "USD", "tc": D("18.50"),
     "lines": (("Licencia anual de software de monitoreo", "43232300", "E48", 1, D("2000.00")),),
     "request": "Servicios Digitales de Occidente, 2026-10-08: invoice in USD; we wire the USD to your USD account today.",
     "errors": ()},
    {"id": "F08", "tipo": "I", "customer": "GMB", "fecha": date(2026, 10, 5), "metodo": "PPD", "forma": "99",
     "uso": "G03", "lines": (("Calibracion de equipos de medicion", "81101700", "E48", 1, D("12000.00")),),
     "request": "Grupo Manufacturero del Bajio, 2026-10-05: calibration of our gauges; 30 days of credit, we will pay by transfer.",
     "errors": (("Comprobante/@FormaPago", "99", "03"),)},
    {"id": "F09", "tipo": "I", "customer": "CNO", "fecha": date(2026, 10, 7), "metodo": "PUE", "forma": "03",
     "uso": "G01", "lines": (("Valvula de control", "40141600", "H87", 2, D("8000.00")),),
     "request": "Comercializadora del Norte, S.A. de C.V., 2026-10-07: invoice the 2 control valves to COMERCIALIZADORA DEL NORTE SA DE CV; paid today by SPEI.",
     "errors": (("Comprobante/Receptor/@Nombre", "COMERCIALIZADORA DEL NORTE", "COMERCIALIZADORA DEL NORTE SA DE CV"),)},
    {"id": "F10", "tipo": "I", "customer": "CNO", "fecha": date(2026, 10, 12), "metodo": "PUE", "forma": "03",
     "uso": "G01", "lines": (("Manometro digital", "41111900", "H87", 5, D("4500.00")),),
     "request": "Comercializadora del Norte, 2026-10-12: the gauges go to our Apodaca branch, CP 64010, please put that on the invoice. Paid today by SPEI.",
     "errors": (("Comprobante/Receptor/@DomicilioFiscalReceptor", "66220", "64010"),)},
    {"id": "F11", "tipo": "I", "customer": "ALO", "fecha": date(2026, 10, 13), "metodo": "PUE", "forma": "03",
     "uso": "G01", "lines": (("Filtro industrial", "40161500", "H87", 8, D("6000.00")),),
     "request": "Alimentos de Occidente, 2026-10-13: 8 industrial filters, paid today by SPEI.",
     "errors": (("Comprobante/Receptor/@RegimenFiscalReceptor", "601", "603"),)},
    {"id": "F12", "tipo": "E", "customer": "PERA", "fecha": date(2026, 10, 16), "metodo": "PUE", "forma": "04",
     "uso": "G02", "related": ("01", ("F04",)), "drop": "Comprobante/CfdiRelacionados",
     "lines": (("Descuento", "84111506", "ACT", 1, D("300.00")),),
     "request": "Ana Sofia Pena Ruiz, 2026-10-16: you agreed a 300.00 plus IVA discount on my tool kit (invoice F04); refund it to my card.",
     "errors": (("Comprobante/CfdiRelacionados/@TipoRelacion", "01", None),
                ("Comprobante/CfdiRelacionados/CfdiRelacionado/@UUID", "UUID:F04", None))},
    {"id": "F13", "tipo": "E", "customer": "ALO", "fecha": date(2026, 10, 29), "metodo": "PUE", "forma": "03",
     "uso": "G02", "related": ("03", ("F03",)),
     "lines": (("Devolucion de bomba dosificadora", "40151500", "H87", 2, D("3600.00")),),
     "request": "Alimentos de Occidente, 2026-10-29: we sent back 2 of the 10 dosing pumps of invoice F03 (they arrived damaged); refund by SPEI.",
     "errors": (("Comprobante/CfdiRelacionados/@TipoRelacion", "03", "01"),)},
    {"id": "F14", "tipo": "G", "fecha": date(2026, 10, 26), "periodicidad": "02", "meses": "10",
     "request": "Counter sales of the week 2026-10-19 to 2026-10-25, not invoiced to any customer (tickets T-5101 to T-5103).",
     "errors": (("Comprobante/Receptor/@DomicilioFiscalReceptor", "64000", "66220"),
                ("Comprobante/InformacionGlobal/@Meses", "10", "09"))},
    {"id": "F15", "tipo": "I", "customer": "SDO", "fecha": date(2026, 10, 20), "metodo": "PUE", "forma": "03",
     "uso": "G03", "lines": (("Capacitacion en mantenimiento predictivo", "86101700", "E48", 1, D("6000.00")),
                             ("Soporte tecnico remoto", "81111800", "E48", 1, D("2000.00"))),
     "request": "Servicios Digitales de Occidente, 2026-10-20: training and remote support, paid today by SPEI.",
     "errors": (("Comprobante/Conceptos/Concepto[2]/@ObjetoImp", "02", "01"),)},
    {"id": "F16", "tipo": "I", "customer": "GMB", "fecha": date(2026, 10, 22), "metodo": "PUE", "forma": "03",
     "uso": "G01", "lines": (("Tablero electrico de control", "39121000", "H87", 1, D("7500.00")),),
     "request": "Grupo Manufacturero del Bajio, 2026-10-22: electrical control board, paid today by SPEI.",
     "errors": (("Comprobante/Conceptos/Concepto/Impuestos/Traslados/Traslado/@TasaOCuota", "0.160000", "0.16"),)},
    {"id": "F17", "tipo": "P", "customer": "GMB", "fecha": date(2026, 10, 5), "pays": "X1", "fecha_pago": date(2026, 9, 30),
     "monto": D("34800.00"), "parcialidad": 1, "saldo_ant": D("34800.00"), "late": False,
     "request": "Payment received 2026-09-30 by SPEI for invoice A-0870.", "errors": ()},
    {"id": "F18", "tipo": "P", "customer": "GMB", "fecha": date(2026, 10, 21), "pays": "F02", "fecha_pago": date(2026, 10, 20),
     "monto": D("29000.00"), "parcialidad": 1, "saldo_ant": D("58000.00"), "late": False,
     "request": "Payment received 2026-10-20 by SPEI, first part of the line maintenance invoice (F02).",
     "errors": (("Comprobante/Complemento/Pagos/Pago/DoctoRelacionado/@NumParcialidad", "1", "2"),)},
    {"id": "F19", "tipo": "P", "customer": "CNO", "fecha": date(2026, 10, 15), "pays": "X3", "fecha_pago": date(2026, 10, 14),
     "moneda_p": "USD", "tc_p": D("18.20"), "monto": D("1000.00"), "pagado": D("18200.00"), "parcialidad": 1,
     "saldo_ant": D("23200.00"), "late": False,
     "request": "Payment received 2026-10-14: USD 1,000.00 wired to our USD account, part of invoice A-0891 (MXN).",
     "errors": (("Comprobante/Complemento/Pagos/Pago/DoctoRelacionado/@EquivalenciaDR", "18.20", "0.0549450549"),)},
    {"id": "F20", "tipo": "P", "customer": "ALO", "fecha": date(2026, 10, 19), "pays": "X4", "fecha_pago": date(2026, 10, 16),
     "monto": D("17400.00"), "parcialidad": 1, "saldo_ant": D("17400.00"), "late": False,
     "request": "Payment received 2026-10-16 by SPEI for invoice A-0897.",
     "errors": (("Comprobante/@FormaPago", None, "03"), ("Comprobante/@MetodoPago", None, "PUE"))},
    {"id": "F21", "tipo": "I", "customer": "SDO", "fecha": date(2026, 10, 23), "metodo": "PUE", "forma": "03",
     "uso": "G03", "lines": (("Mantenimiento de servidores", "81111800", "E48", 1, D("10000.00")),),
     "request": "Servicios Digitales de Occidente, 2026-10-23: server maintenance, paid today by SPEI.",
     "errors": (("Comprobante/@Total", "11600.00", "11160.00"),)},
    {"id": "F22", "tipo": "P", "customer": "SDO", "fecha": date(2026, 10, 7), "pays": "X2", "fecha_pago": date(2026, 9, 29),
     "monto": D("13920.00"), "parcialidad": 1, "saldo_ant": D("13920.00"), "late": True,
     "request": "Payment received 2026-09-29 by SPEI for invoice A-0884.", "errors": ()},
)

# --------------------------------------------------------------------------- T10
T10_ISSUERS = {
    "TIN": {"Rfc": SELLER["Rfc"], "Nombre": SELLER["Nombre"], "persona": "moral", "RegimenFiscal": "601"},
    "LUNA": {"Rfc": "LUER800715HK2", "Nombre": "ROBERTO LUNA ESCALANTE", "persona": "fisica", "RegimenFiscal": "612"},
    "TBA": {"Rfc": "TBA100915MX3", "Nombre": "TRANSPORTES DEL BAJIO", "persona": "moral", "RegimenFiscal": "601"},
}
# reason: "stands" (the operation subsists, the CFDI has errors), "not_done" (the operation did not happen),
# "duplicate" (issued twice). related: CFDIs that relate to this one, as (id, kind) with kind "P" or "E".
T10_REQUESTS = (
    {"id": "R1", "issuer": "TIN", "tipo": "I", "desc": "CFDI de ingreso PUE, total 980.00, to a company in Mexico",
     "total": D("980.00"), "issued": date(2026, 10, 5), "request": date(2026, 10, 20), "reason": "stands",
     "text": "The unit price is wrong; the sale stands at the right price."},
    {"id": "R2", "issuer": "TIN", "tipo": "P", "desc": "CFDI de pago (Complemento de Pagos 2.0) for a payment of 600.00",
     "total": D("600.00"), "issued": date(2026, 10, 6), "request": date(2026, 10, 21), "reason": "stands",
     "text": "The amount paid is recorded wrong; the payment stands."},
    {"id": "R3", "issuer": "TIN", "tipo": "I", "desc": "CFDI de ingreso PUE, total 58,000.00, to a company in Mexico",
     "total": D("58000.00"), "issued": date(2026, 11, 13), "request": date(2026, 11, 17), "reason": "stands",
     "text": "The UsoCFDI is wrong; the sale stands."},
    {"id": "R4", "issuer": "TIN", "tipo": "I", "desc": "CFDI de ingreso PUE, total 58,000.00, to a company in Mexico",
     "total": D("58000.00"), "issued": date(2026, 10, 13), "request": date(2026, 10, 15), "reason": "not_done",
     "text": "The customer called the order off before delivery and paid nothing."},
    {"id": "R5", "issuer": "TIN", "tipo": "E", "desc": "CFDI de egreso (credit note), total 12,000.00, to a company in Mexico",
     "total": D("12000.00"), "issued": date(2026, 10, 20), "request": date(2026, 10, 28), "reason": "duplicate",
     "text": "The same credit note was issued twice by mistake; this is the second copy."},
    {"id": "R6", "issuer": "TIN", "tipo": "I", "desc": "CFDI de ingreso PPD, total 116,000.00, to a company in Mexico",
     "total": D("116000.00"), "issued": date(2026, 9, 1), "request": date(2026, 10, 26), "reason": "stands",
     "related": (("P1", "P"), ("P2", "P")),
     "text": "The unit price is wrong; the sale stands. Two payments were received and documented in payment CFDIs P1 and P2, which relate to this invoice."},
    {"id": "R7", "issuer": "TIN", "tipo": "I", "desc": "CFDI de ingreso PUE, total 34,800.00, to a company in Mexico",
     "total": D("34800.00"), "issued": date(2025, 11, 15), "request": date(2026, 3, 25), "reason": "not_done",
     "text": "The sale fell through: nothing was delivered and the customer was refunded in full."},
    {"id": "R8", "issuer": "TIN", "tipo": "I", "desc": "CFDI de ingreso PUE, total 34,800.00, to a company in Mexico (same case as R7, asked later)",
     "total": D("34800.00"), "issued": date(2025, 11, 15), "request": date(2026, 4, 8), "reason": "not_done",
     "text": "The sale fell through: nothing was delivered and the customer was refunded in full."},
    {"id": "R9", "issuer": "LUNA", "tipo": "I", "desc": "CFDI de ingreso PUE, total 23,200.00, to a company in Mexico",
     "total": D("23200.00"), "issued": date(2025, 12, 10), "request": date(2026, 4, 22), "reason": "not_done",
     "text": "The consulting service was never provided and the fee was refunded."},
    {"id": "R10", "issuer": "TIN", "tipo": "N", "desc": "CFDI de nómina for one employee, first half of October",
     "total": D("8500.00"), "issued": date(2026, 10, 15), "request": date(2026, 10, 27), "reason": "stands",
     "text": "One perception was recorded with the wrong amount; the payment to the employee stands."},
    {"id": "R11", "issuer": "TIN", "tipo": "I", "foreign": True,
     "desc": "CFDI de ingreso PUE, total 90,000.00, to a customer resident abroad (Rfc XEXX010101000)",
     "total": D("90000.00"), "issued": date(2026, 10, 1), "request": date(2026, 10, 20), "reason": "stands",
     "text": "The unit price is wrong; the export sale stands."},
    {"id": "R12", "issuer": "TBA", "tipo": "I", "carta_porte": "15101505",
     "desc": "CFDI de ingreso for a freight service, with Complemento Carta Porte; goods transported (BienesTransp): 15101505 Combustible Diesel",
     "total": D("46400.00"), "issued": date(2026, 10, 7), "request": date(2026, 10, 9), "reason": "stands",
     "text": "The weight of the goods transported is wrong; the service stands."},
    {"id": "R13", "issuer": "TIN", "tipo": "I", "desc": "CFDI de ingreso PUE, total 46,400.00, to a company in Mexico",
     "total": D("46400.00"), "issued": date(2026, 10, 2), "request": date(2026, 10, 29), "reason": "not_done",
     "related": (("E1", "E"),),
     "text": "The sale did not happen and the customer was refunded. A credit note E1 (TipoRelacion 01) for a discount relates to this invoice; it is void too."},
)
# Non-business days of CFF art. 12 that fall in the requests' windows, besides Saturdays and Sundays.
T10_HOLIDAYS = (date(2026, 1, 1), date(2026, 2, 2), date(2026, 3, 16), date(2026, 5, 1), date(2026, 9, 16),
                date(2026, 11, 16), date(2026, 12, 25))
FUEL_KEYS = ("15101505", "15101514", "15101515")

# --------------------------------------------------------------------------- T11
T11_ISSUERS = {
    "STORE": {"Rfc": "TRA140620MQ1", "Nombre": "TIENDAS DEL RIO DE ATEMAJAC", "persona": "moral",
              "RegimenFiscal": "601", "LugarExpedicion": "44100"},
    "RESICO": {"Rfc": "MOGA880214PL3", "Nombre": "ALICIA MORENO GARCIA", "persona": "fisica",
               "RegimenFiscal": "626", "LugarExpedicion": "45500"},
    "RIF": {"Rfc": "RAHE750903CV8", "Nombre": "ERNESTO RAMOS HERRERA", "persona": "fisica",
            "RegimenFiscal": "621", "LugarExpedicion": "47600"},
    "FUEL": {"Rfc": "SVE091112RT6", "Nombre": "SERVICIO VALLARTA EXPRESS", "persona": "moral",
             "RegimenFiscal": "601", "LugarExpedicion": "48300"},
    "CASH": {"Rfc": "VEDL820611BK4", "Nombre": "LUIS VEGA DURAN", "persona": "fisica",
             "RegimenFiscal": "612", "LugarExpedicion": "44600"},
}
# S1 tickets of Wednesday 2026-10-14: (ticket, total with IVA 16%, FormaPago).
T11_S1_TICKETS = (("A-1001", D("1392.00"), "01"), ("A-1002", D("1160.00"), "01"), ("A-1003", D("2320.00"), "04"),
                  ("A-1004", D("696.00"), "01"))
T11_S1_GLOBAL_UUID = synthetic_uuid("T11-S1-global")
T11_S6_GLOBAL_UUID = synthetic_uuid("T11-S6-global")
T11_S5_CUSTOMER = {"Rfc": "QUMA910508JU2", "Nombre": "MARCOS QUINTERO MATA", "RegimenFiscal": "612",
                   "DomicilioFiscalReceptor": "44130"}
T11_S6_CUSTOMER = {"Rfc": "FLE150301KD7", "Nombre": "FLETES LOS ENCINOS", "RegimenFiscal": "601",
                   "DomicilioFiscalReceptor": "48290"}
# Monthly sales totals with IVA 16% for the RESICO and former-RIF issuers.
T11_MONTH_TOTALS = {"RESICO": {9: D("37120.00"), 10: D("41760.00")}, "RIF": {9: D("29000.00"), 10: D("31320.00")}}
T11_S7_SALE = {"total": D("11600.00"), "paid": ((date(2026, 10, 10), D("5800.00")), (date(2026, 11, 10), D("5800.00")))}

# --------------------------------------------------------------------------- T12
T12_MIN_WAGE = D("315.04")  # general zone, daily, 2026
T12_UMA_DAILY = D("117.31")  # INEGI, DOF 09-01-2026, in force from 2026-02-01
T12_UMA_MONTHLY = D("3566.22")
# RMF 2026 Annex 8, B.V: monthly tariff of LISR art. 96 (lower limit, fixed fee, percent on the excess).
T12_TARIFF = (
    (D("0.01"), D("0.00"), D("1.92")), (D("844.60"), D("16.22"), D("6.40")), (D("7168.52"), D("420.95"), D("10.88")),
    (D("12598.03"), D("1011.68"), D("16.00")), (D("14644.65"), D("1339.14"), D("17.92")),
    (D("17533.65"), D("1856.84"), D("21.36")), (D("35362.84"), D("5665.16"), D("23.52")),
    (D("55736.69"), D("10457.09"), D("30.00")), (D("106410.51"), D("25659.23"), D("32.00")),
    (D("141880.67"), D("37009.69"), D("34.00")), (D("425642.00"), D("133488.54"), D("35.00")),
)
T12_TARIFF_UPPER = (D("844.59"), D("7168.51"), D("12598.02"), D("14644.64"), D("17533.64"), D("35362.83"),
                    D("55736.68"), D("106410.50"), D("141880.66"), D("425641.99"), None)
# Decree DOF 31-12-2025: monthly subsidy = monthly UMA x 15.02% for taxable income up to 11,492.66.
T12_SUBSIDY_RATE = D("0.1502")
T12_SUBSIDY_LIMIT = D("11492.66")
T12_SUBSIDY_PREAMBLE = D("536.22")  # amount stated in the decree's preamble; accepted too (author decision)
# December 2026 monthly payroll (30 days). Items: (kind, amount, note shown to the model).
T12_EMPLOYEES = (
    {"id": "E1", "name": "JOSE LUIS CANO REYES", "min_wage": True, "salary_note": "general minimum wage, 315.04 per day",
     "items": (("sueldo", D("9451.20"), "December salary, 30 days at 315.04"),
               ("horas_extra", D("472.56"), "6 hours of double-time overtime in the week of 2026-12-07 (2 hours on 3 days), at 2 x 39.38 per hour"),
               ("aguinaldo", D("4725.60"), "aguinaldo of 15 days (the legal minimum) at 315.04"))},
    {"id": "E2", "name": "MARIA FERNANDA ORTIZ LEAL", "min_wage": False, "salary_note": "11,000.00 per month",
     "items": (("sueldo", D("11000.00"), "December salary"),
               ("aguinaldo", D("5500.00"), "aguinaldo of 15 days"))},
    {"id": "E3", "name": "RAUL MEDINA SOTO", "min_wage": False,
     "salary_note": "part-time, 5 hours a day at 48.00 per hour (240.00 per day)",
     "items": (("sueldo", D("7200.00"), "December salary, 30 days at 240.00"),
               ("aguinaldo", D("3600.00"), "aguinaldo of 15 days"))},
    {"id": "E4", "name": "CLAUDIA IBARRA NUNEZ", "min_wage": False, "salary_note": "24,000.00 per month (800.00 per day, 100.00 per hour)",
     "items": (("sueldo", D("24000.00"), "December salary"),
               ("horas_extra", D("1600.00"), "8 hours of double-time overtime in the week of 2026-12-14 (3, 3 and 2 hours on three days), at 2 x 100.00 per hour"),
               ("prima_vacacional", D("2400.00"), "vacation premium: 25% of 12 days of vacation taken in December"),
               ("aguinaldo", D("12000.00"), "aguinaldo of 15 days"))},
    {"id": "E5", "name": "ARTURO SALAZAR VILLA", "min_wage": False, "salary_note": "60,000.00 per month",
     "items": (("sueldo", D("60000.00"), "December salary"),
               ("aguinaldo", D("60000.00"), "aguinaldo of 30 days"))},
    {"id": "E6", "name": "PATRICIA LUNA ROBLES", "min_wage": False, "salary_note": "9,900.00 per month (330.00 per day)",
     "items": (("sueldo", D("9900.00"), "December salary"),
               ("aguinaldo", D("4950.00"), "aguinaldo of 15 days"))},
)
T12_PERCEPTION_KEYS = {"sueldo": "001", "aguinaldo": "002", "horas_extra": "019", "prima_vacacional": "021"}
