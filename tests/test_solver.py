"""The reference solver must reproduce the values written by hand in each task spec (tasks/*/README.md).

These numbers are typed in here independently of the solver, so a solver bug cannot silently change a reference.
"""

from cfdi_eval.solver import solve_t1, solve_t2, solve_t3, solve_t4, solve_t5, solve_t6, solve_t7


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
