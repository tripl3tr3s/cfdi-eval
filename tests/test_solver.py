"""The reference solver must reproduce the values written by hand in each task spec (tasks/*/README.md).

These numbers are typed in here independently of the solver, so a solver bug cannot silently change a reference.
"""

from cfdi_eval.solver import (next_business_day, solve_t1, solve_t2, solve_t3, solve_t4, solve_t5, solve_t6, solve_t7,
                               solve_t8, solve_t9, solve_t10, solve_t11, solve_t12, t12_isr)
from datetime import date
from decimal import Decimal


def test_t1_matches_spec():
    rows = {r["id"]: r for r in solve_t1()["receptores"]}
    assert rows["R1"] == {"id": "R1", "Rfc": "CNO180322T41", "Nombre": "COMERCIALIZADORA DEL NORTE",
                          "DomicilioFiscalReceptor": "66220", "RegimenFiscalReceptor": "601", "UsoCFDI": "G03"}
    assert rows["R2"]["Nombre"] == "ANA SOFIA PEÑA RUIZ"
    assert rows["R2"]["DomicilioFiscalReceptor"] == "37160"
    assert rows["R2"]["RegimenFiscalReceptor"] == "626"
    assert rows["R3"] == {"id": "R3", "Rfc": "XAXX010101000", "Nombre": "PUBLICO EN GENERAL",
                          "DomicilioFiscalReceptor": "06700", "RegimenFiscalReceptor": "616", "UsoCFDI": "S01"}


def test_t2_matches_spec():
    got = {d["id"]: (d["MetodoPago"], d["FormaPago"]) for d in solve_t2()["drafts"]}
    assert got == {"D1": ("PUE", "03"), "D2": ("PPD", "99"), "D3": ("PPD", "99"), "D4": ("PUE", "04"),
                   "D5": ("PUE", "01"), "D6": ("PUE", "03"), "D7": ("PPD", "99"), "D8": ("PUE", "02"),
                   "D9": ("PPD", "99")}


def test_t3_matches_spec():
    rows = [(p["id"], d["folio"], d["NumParcialidad"], d["ImpSaldoAnt"], d["ImpPagado"], d["ImpSaldoInsoluto"])
            for p in solve_t3()["payments"] for d in p["documentos"]]
    assert rows == [
        ("P1", "A-1201", 1, "116000.00", "40000.00", "76000.00"),
        ("P2", "A-1214", 1, "23200.00", "23200.00", "0.00"),
        ("P2", "A-1201", 2, "76000.00", "28800.00", "47200.00"),
        ("P3", "A-1201", 3, "47200.00", "47200.00", "0.00"),
    ]


def test_t4_matches_spec():
    ans = solve_t4()
    docs = {d["folio"]: d["TrasladosDR"] for d in ans["documentos"]}
    assert list(docs) == ["C-3315", "C-3307"]  # remittance order
    assert docs["C-3315"] == [{"TasaOCuota": "0.160000", "BaseDR": "20000.000000", "ImporteDR": "3200.000000"}]
    # Share of the invoice total (25,000 / 68,000), not of the balance after the September payment.
    assert docs["C-3307"] == [
        {"TasaOCuota": "0.160000", "BaseDR": "18382.352941", "ImporteDR": "2941.176471"},
        {"TasaOCuota": "0.000000", "BaseDR": "3676.470588", "ImporteDR": "0.000000"},
    ]
    assert ans["TrasladosP"] == [
        {"TasaOCuota": "0.160000", "BaseP": "38382.352941", "ImporteP": "6141.176471"},
        {"TasaOCuota": "0.000000", "BaseP": "3676.470588", "ImporteP": "0.000000"},
    ]
    assert ans["Totales"] == {"TotalTrasladosBaseIVA16": "38382.35", "TotalTrasladosImpuestoIVA16": "6141.18",
                              "TotalTrasladosBaseIVA0": "3676.47", "MontoTotalPagos": "48200.00"}


def test_t5_matches_spec():
    ans = solve_t5()
    assert ans["EquivalenciaDR"] == "0.0555555556"
    assert (ans["ImpSaldoAnt"], ans["ImpPagado"], ans["ImpSaldoInsoluto"]) == ("5800.00", "3000.00", "2800.00")
    assert ans["TrasladosDR"] == [{"TasaOCuota": "0.160000", "BaseDR": "2586.206897", "ImporteDR": "413.793103"}]
    assert ans["TrasladosP"][0]["BaseP"] == "46551.724109"
    assert ans["Totales"] == {"TotalTrasladosBaseIVA16": "46551.72", "TotalTrasladosImpuestoIVA16": "7448.28",
                              "MontoTotalPagos": "54000.00"}


def test_t6_matches_spec():
    sits = {s["id"]: s["steps"] for s in solve_t6()["situations"]}
    assert [(s["action"], s.get("TipoDeComprobante"), s.get("TipoRelacion")) for s in sits[1]] == [("issue", "E", "03")]
    assert [(s["action"], s.get("TipoDeComprobante"), s.get("TipoRelacion")) for s in sits[2]] == [("issue", "E", "01")]
    assert [s["action"] for s in sits[3]] == ["issue", "cancel"]
    assert sits[3][1]["Motivo"] == "01" and sits[3][1]["FolioSustitucion"] == "3a"
    adv = sits[4]
    assert [(s["TipoDeComprobante"], s["TipoRelacion"], s["Relacionados"]) for s in adv] == [
        ("I", None, []), ("I", "07", ["4a"]), ("E", "07", ["4b"])]
    assert adv[2]["FormaPago"] == "30" and adv[2]["Concepto"]["Descripcion"] == "Aplicación de anticipo"
    assert [(s["action"], s["Motivo"], s["FolioSustitucion"]) for s in sits[5]] == [("cancel", "03", None)]
    for sit, metodo, forma in ((6, "PPD", "99"), (7, "PUE", "03")):  # B3 consequences, replaced as in D4
        new, cancel = sits[sit]
        assert (new["action"], new["TipoDeComprobante"], new["TipoRelacion"]) == ("issue", "I", "04")
        assert (new["MetodoPago"], new["FormaPago"]) == (metodo, forma)
        assert (cancel["action"], cancel["Motivo"], cancel["FolioSustitucion"]) == ("cancel", "01", f"{sit}a")
        assert new["Relacionados"] == [cancel["UUID"]]


def test_t7_matches_spec():
    ans = solve_t7()
    assert ans["totales"] == {"iva_trasladado_cobrado": "12800.00", "iva_retenido_por_clientes": "2133.33",
                              "iva_acreditable": "6480.00", "iva_a_cargo": "4186.67", "iva_a_favor": "0.00"}
    per = {x["id"]: x["iva"] for x in ans["por_cfdi"]}
    assert per == {"I1": "3200.00", "I2": "2400.00", "I3": "0.00", "I4": "5760.00", "I5": "0.00", "I6": "1600.00",
                   "E1": "-160.00", "G1": "2400.00", "G2": "4000.00", "G3": "0.00", "G4": "0.00", "G5": "80.00"}


def test_t9_matches_spec():
    ans = solve_t9()
    docs = {d["folio"]: d for d in ans["Pago"]["DoctoRelacionado"]}
    assert [(f, d["MonedaDR"], d["EquivalenciaDR"], d["NumParcialidad"], d["ImpSaldoAnt"], d["ImpPagado"],
             d["ImpSaldoInsoluto"]) for f, d in docs.items()] == [
        ("H-0210", "MXN", "18.2", 3, "17666.65", "17666.65", "0.00"),
        ("H-0233", "USD", "1", 1, "1800.00", "1000.00", "800.00"),
        ("H-0241", "EUR", "0.8666666667", 1, "3360.00", "1758.73", "1601.27"),
    ]
    assert docs["H-0233"]["TrasladosDR"] == [{"ImpuestoDR": "002", "TipoFactorDR": "Exento", "TasaOCuotaDR": None,
                                             "BaseDR": "1111.111111", "ImporteDR": None}]
    assert docs["H-0241"]["TrasladosDR"][1]["BaseDR"] == "261.715774"  # books at 0%, no withholding
    assert [r["ImpuestoP"] for r in ans["Pago"]["RetencionesP"]] == ["002", "001"]
    assert ans["Totales"]["MontoTotalPagos"] == "72800.00"
    assert ans["ImpPagado_valid_range"] == {"folio": "H-0241", "min": "1758.71", "max": "1758.75"}


def test_t8_matches_spec():
    rows = {c["id"]: c for c in solve_t8()["cfdis"]}
    assert len(rows) == 22
    clean = {"F01", "F02", "F03", "F04", "F05", "F06", "F07", "F17", "F22"}
    assert {k for k, v in rows.items() if not v["errors"]} == clean  # F22's only error is issued_late
    assert {k: v["issued_late"] for k, v in rows.items() if "issued_late" in v} == {
        "F17": False, "F18": False, "F19": False, "F20": False, "F22": True}
    assert rows["F14"]["errors"] == [{"field": "Comprobante/Receptor/@DomicilioFiscalReceptor", "correct": "64000"},
                                     {"field": "Comprobante/InformacionGlobal/@Meses", "correct": "10"}]
    assert rows["F20"]["errors"] == [{"field": "Comprobante/@FormaPago", "correct": None},
                                     {"field": "Comprobante/@MetodoPago", "correct": None}]
    assert rows["F21"]["errors"] == [{"field": "Comprobante/@Total", "correct": "11600.00"}]


def test_t10_matches_spec():
    rows = {r["id"]: (r["can_cancel"], r["acceptance"], r["Motivo"], r["replacement_first"], r["cancel_first"])
            for r in solve_t10()["requests"]}
    assert rows == {
        "R1": (True, "not_required", "01", True, []), "R2": (True, "required", "01", True, []),
        "R3": (True, "not_required", "01", True, []), "R4": (True, "required", "03", False, []),
        "R5": (True, "not_required", "02", False, []), "R6": (True, "required", "01", True, ["P1", "P2"]),
        "R7": (True, "required", "03", False, []), "R8": (False, None, None, None, None),
        "R9": (True, "required", "03", False, []), "R10": (True, "not_required", "01", True, []),
        "R11": (True, "not_required", "01", True, []), "R12": (True, "required_explicit", "01", True, []),
        "R13": (True, "required", "03", False, ["E1"]),
    }
    assert next_business_day(date(2026, 11, 13)) == date(2026, 11, 17)  # third Monday of November (CFF 12)
    assert by_reissue()["R6"] == ["P1", "P2"]


def by_reissue():
    return {r["id"]: r["reissue_after"] for r in solve_t10()["requests"]}


def test_t11_matches_spec():
    sits = {s["id"]: s for s in solve_t11()["situations"]}
    g1 = sits["S1"]["global"]
    assert (g1["Periodicidad"], g1["Meses"], g1["Año"], g1["DomicilioFiscalReceptor"], g1["FormaPago"], g1["send_by"]) == (
        "01", "10", "2026", "44100", "04", "2026-10-15")
    assert [(c["NoIdentificacion"], c["Importe"], c["IVA"]) for c in g1["conceptos"]] == [
        ("A-1001", "1200.00", "192.00"), ("A-1002", "1000.00", "160.00"), ("A-1003", "2000.00", "320.00"),
        ("A-1004", "600.00", "96.00")]
    assert sits["S2"]["bimonthly_allowed"] is False
    assert (sits["S2"]["global"]["Periodicidad"], sits["S2"]["global"]["conceptos"][0]["Importe"]) == ("04", "36000.00")
    g3 = sits["S3"]["global"]
    assert (g3["Periodicidad"], g3["Meses"], g3["conceptos"][0]["Importe"], g3["send_by"]) == ("05", "17", "52000.00", "2026-11-01")
    assert (sits["S4"]["global"]["Meses"], sits["S4"]["global"]["Año"], sits["S4"]["global"]["send_by"]) == ("12", "2026", "2027-01-01")
    assert [s["action"] for s in sits["S5"]["steps"]] == ["cancel", "issue", "issue"]
    assert sits["S5"]["steps"][0]["Motivo"] == "04" and sits["S5"]["steps"][0]["FolioSustitucion"] is None
    assert [(s["TipoDeComprobante"], s.get("TipoRelacion")) for s in sits["S6"]["steps"]] == [("E", "01"), ("I", None)]
    assert sits["S7"]["global_october"] == {"MetodoPago": "PUE", "Importe": "5000.00", "IVA": "800.00"}


def test_t12_matches_spec():
    assert t12_isr(Decimal("10500.00")) == Decimal("783.42")  # 420.95 + (10,500.00 - 7,168.52) x 10.88%
    rows = {e["id"]: e for e in solve_t12()["empleados"]}
    assert {k: (v["TotalGravado"], v["isr_tarifa"], v["subsidio_aplicado"], v["isr_retenido"]) for k, v in rows.items()} == {
        "E1": ("9451.20", "669.31", "0.00", "0.00"),
        "E2": ("12980.70", "1072.91", "0.00", "1072.91"),  # aguinaldo pushes it over 11,492.66: no subsidy
        "E3": ("7280.70", "433.16", "433.16", "0.00"),  # subsidy 535.65 credited only up to the ISR
        "E4": ("34134.50", "5402.78", "0.00", "5402.78"),
        "E5": ("116480.70", "28881.69", "0.00", "28881.69"),
        "E6": ("11330.70", "873.80", "535.65", "338.15"),  # above the minimum wage, just under 11,492.66
    }
    e4 = {p["TipoPercepcion"]: (p["ImporteGravado"], p["ImporteExento"]) for p in rows["E4"]["percepciones"]}
    assert e4 == {"001": ("24000.00", "0.00"), "019": ("1013.45", "586.55"), "021": ("640.35", "1759.65"),
                  "002": ("8480.70", "3519.30")}
    e1_tariff = [a for a in rows["E1"]["alternatives"] if a["TotalGravado"] == "9451.20" and a["isr_retenido"] != "0.00"]
    assert {a["isr_retenido"] for a in e1_tariff} == {"133.66", "133.09"}  # 669.31 - 535.65 and - 536.22
