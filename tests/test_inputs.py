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


def test_committed_inputs_match_generator(tmp_path):
    shutil.copytree(ROOT / "rulebook", tmp_path / "rulebook")
    write_all(tmp_path)
    for task, folder in TASK_DIRS.items():
        fresh = tmp_path / "tasks" / folder
        committed = ROOT / "tasks" / folder
        assert (fresh / "instruction.txt").read_text() == (committed / "instruction.txt").read_text(), task
        fresh_inputs = sorted(p.name for p in (fresh / "input").iterdir())
        assert fresh_inputs == sorted(p.name for p in (committed / "input").iterdir()), task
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
}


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
    conceptos = root.findall(f"{CFDI}Conceptos/{CFDI}Concepto")
    subtotal = sum(Decimal(c.get("Importe")) for c in conceptos)
    assert subtotal == Decimal(root.get("SubTotal"))
    tras = sum(Decimal(t.get("Importe")) for c in conceptos for t in c.iter(f"{CFDI}Traslado"))
    rets = sum(Decimal(r.get("Importe")) for c in conceptos for r in c.iter(f"{CFDI}Retencion"))
    assert subtotal + tras - rets == Decimal(root.get("Total"))


def test_t7_bank_statement_matches_payments():
    rows = (ROOT / "tasks" / TASK_DIRS["T7"] / "input" / "estado_de_cuenta_octubre.csv").read_text().splitlines()[1:]
    non_cash = [p for d in S.T7_DOCUMENTS for p in d["payments"] if p[3] != "01"]
    assert len(rows) == len(non_cash)


def test_no_em_dash_anywhere():
    for path in ROOT.rglob("*"):
        if path.is_file() and ".venv" not in path.parts and ".git" not in path.parts and path.suffix in {
                ".py", ".md", ".txt", ".csv", ".xml", ".json", ".example"}:
            assert chr(0x2014) not in path.read_text(encoding="utf-8"), path
