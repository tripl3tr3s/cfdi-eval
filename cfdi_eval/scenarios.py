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
