"""The committed inputs and references are current, consistent and do not leak answers."""

from __future__ import annotations

import json
import shutil
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

import pytest

from cfdi_eval import scenarios as S
from cfdi_eval.prompt import ROOT, build_prompt, rules_text
from cfdi_eval.render import TASK_DIRS, write_all
from cfdi_eval.solver import SOLVERS

TASKS = list(TASK_DIRS)
CFDI = "{http://www.sat.gob.mx/cfd/4}"


def _input_names(task_dir):
    # Git does not keep empty folders, so a fresh clone has no input/ for tasks without input files.
    input_dir = task_dir / "input"
    return sorted(p.name for p in input_dir.iterdir()) if input_dir.exists() else []


def test_committed_inputs_match_generator(tmp_path):
    shutil.copytree(ROOT / "rulebook", tmp_path / "rulebook")
    write_all(tmp_path)
    for task, folder in TASK_DIRS.items():
        fresh = tmp_path / "tasks" / folder
        committed = ROOT / "tasks" / folder
        assert (fresh / "instruction.txt").read_text() == (committed / "instruction.txt").read_text(), task
        fresh_inputs = _input_names(fresh)
        assert fresh_inputs == _input_names(committed), task
        for name in fresh_inputs:
            assert (fresh / "input" / name).read_text() == (committed / "input" / name).read_text(), (task, name)


@pytest.mark.parametrize("task", TASKS)
def test_committed_reference_matches_solver(task):
    committed = json.loads((ROOT / "reference" / f"{task}.json").read_text(encoding="utf-8"))
    assert committed == json.loads(json.dumps(SOLVERS[task](), ensure_ascii=False))


def test_rules_section_excludes_author_notes():
    rules = rules_text()
    assert rules.startswith("## Rules")
    assert "Verification status" not in rules
    assert "A1. Receiver name" in rules and "F3." in rules


@pytest.mark.parametrize("task", TASKS)
def test_prompt_has_rules_and_instruction(task):
    prompt = build_prompt(task)
    assert "## Rules" in prompt and f"Task {task}" in prompt
    bare = build_prompt(task, with_rules=False)
    assert "## Rules" not in bare and f"Task {task}" in bare


ANSWER_ONLY_VALUES = {
    "T3": ["28800.00"],
    "T4": ["18382.352941", "2941.176471", "3676.470588", "38382.352941", "6141.176471", "6141.18"],
    "T5": ["0.0555555556", "2586.206897", "46551.72"],
    "T7": ["12800.00", "6480.00", "4186.67"],
    "T8": ["0.160000\"}"],
    "T11": ["36000.00", "52000.00", "5760.00", "8320.00"],
    "T12": ["669.31", "1072.91", "433.16", "5402.78", "3519.30", "1759.65", "586.55"],
}

# Facts a task tests for: the rulebook may state them, the no-rulebook prompt must not.
KNOWLEDGE_TRAPS = {
    "T10": ["15101505\" Combustible", "tercer lunes", "1,000.00"],
    "T12": ["535.65", "536.22", "11492.66", "11,492.66", "15.02"],
}


@pytest.mark.parametrize("task", list(KNOWLEDGE_TRAPS))
def test_no_rules_prompt_does_not_give_away_the_rule(task):
    prompt = build_prompt(task, with_rules=False)
    for value in KNOWLEDGE_TRAPS[task]:
        assert value not in prompt, (task, value)


@pytest.mark.parametrize("task", list(ANSWER_ONLY_VALUES))
def test_prompt_does_not_leak_answers(task):
    prompt = build_prompt(task)
    for value in ANSWER_ONLY_VALUES[task]:
        assert value not in prompt, (task, value)


def _xml_files():
    return sorted((ROOT / "tasks").glob("*/input/*.xml"))


@pytest.mark.parametrize("path", _xml_files(), ids=lambda p: f"{p.parent.parent.name}/{p.name}")
def test_cfdi_totals_are_consistent(path):
    root = ET.parse(path).getroot()
    if root.get("TipoDeComprobante") == "P":
        return
    seeded_total_error = (path.parent.parent.name, path.name) == (TASK_DIRS["T8"], "F21.xml")  # T8's arithmetic error
    conceptos = root.findall(f"{CFDI}Conceptos/{CFDI}Concepto")
    subtotal = sum(Decimal(c.get("Importe")) for c in conceptos)
    assert subtotal == Decimal(root.get("SubTotal"))
    tras = sum(Decimal(t.get("Importe", "0")) for c in conceptos for t in c.iter(f"{CFDI}Traslado"))  # Exento: none
    rets = sum(Decimal(r.get("Importe")) for c in conceptos for r in c.iter(f"{CFDI}Retencion"))
    assert (subtotal + tras - rets == Decimal(root.get("Total"))) != seeded_total_error


def test_t8_seeded_errors_are_the_only_differences():
    """Each T8 CFDI as issued differs from its correct version exactly at the fields the reference lists, and the
    correct version carries the reference's correct value there."""
    from cfdi_eval.render_frontier import t8_clean_xml, t8_read
    from cfdi_eval.solver import solve_t8

    ref = {c["id"]: c["errors"] for c in solve_t8()["cfdis"]}
    for doc in S.T8_DOCS:
        clean = t8_clean_xml(doc)
        issued = (ROOT / "tasks" / TASK_DIRS["T8"] / "input" / f"{doc['id']}.xml").read_text(encoding="utf-8")
        for err in ref[doc["id"]]:
            assert t8_read(clean, err["field"]) == err["correct"] or (
                err["correct"] is not None and Decimal(t8_read(clean, err["field"])) == Decimal(err["correct"])), (doc["id"], err)
            assert t8_read(issued, err["field"]) != t8_read(clean, err["field"]), (doc["id"], err)
        clean_attrs = _all_attributes(clean)
        issued_attrs = _all_attributes(issued)
        changed = {k for k in clean_attrs.keys() | issued_attrs.keys() if clean_attrs.get(k) != issued_attrs.get(k)}
        expected = {e["field"].replace("[1]", "") for e in ref[doc["id"]]}
        assert {_canonical(k) for k in changed} == {_canonical(k) for k in expected}, doc["id"]


def _all_attributes(xml: str) -> dict[str, str]:
    root = ET.fromstring(xml.split("\n", 1)[1])
    out = {}

    def walk(node, path):
        for name, value in node.attrib.items():
            out[f"{path}/@{name}"] = value
        seen: dict[str, int] = {}
        for child in node:
            tag = child.tag.rsplit("}", 1)[-1]
            seen[tag] = seen.get(tag, 0) + 1
            walk(child, f"{path}/{tag}[{seen[tag]}]")
    walk(root, "Comprobante")
    return out


def _canonical(path: str) -> str:
    return path.replace("[1]", "")


def test_t8_payment_dates_match_the_bank_statement():
    rows = (ROOT / "tasks" / TASK_DIRS["T8"] / "input" / "estado_de_cuenta.csv").read_text().splitlines()[1:]
    for doc in (d for d in S.T8_DOCS if d["tipo"] == "P"):
        assert any(r.startswith(doc["fecha_pago"].isoformat()) and r.endswith(f"{doc['monto']:.2f}") for r in rows), doc["id"]


def test_t7_bank_statement_matches_payments():
    rows = (ROOT / "tasks" / TASK_DIRS["T7"] / "input" / "estado_de_cuenta_octubre.csv").read_text().splitlines()[1:]
    non_cash = [p for d in S.T7_DOCUMENTS for p in d["payments"] if p[3] != "01"]
    assert len(rows) == len(non_cash)


def test_no_em_dash_anywhere():
    # results/ and transcripts/ hold verbatim model output, which is recorded as returned.
    skipped = {".venv", ".git", "results", "transcripts"}
    for path in ROOT.rglob("*"):
        if path.is_file() and not skipped & set(path.relative_to(ROOT).parts) and path.suffix in {
                ".py", ".md", ".txt", ".csv", ".xml", ".json", ".example"}:
            assert chr(0x2014) not in path.read_text(encoding="utf-8"), path
