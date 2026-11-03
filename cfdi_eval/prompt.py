"""Assembles the prompt a model receives for one task.

Prompt = the "Rules" section of rulebook/README.md (only in the upper-bound "rules" condition) + the task's
instruction.txt + every input file, each under a header with its file name.
"""

from __future__ import annotations

from pathlib import Path

from .render import TASK_DIRS

ROOT = Path(__file__).resolve().parent.parent
RULES_START = "## Rules"
RULES_END = "## Verification status"


def rules_text(root: Path = ROOT) -> str:
    text = (root / "rulebook" / "README.md").read_text(encoding="utf-8")
    start = text.index(RULES_START)
    end = text.index(RULES_END)
    body = text[start:end].rstrip()
    return body.removesuffix("---").rstrip() + "\n"


def build_prompt(task: str, *, with_rules: bool = True, root: Path = ROOT) -> str:
    task_dir = root / "tasks" / TASK_DIRS[task]
    parts = []
    if with_rules:
        parts.append("You are given a rulebook for Mexican CFDI 4.0 e-invoicing and cash-basis IVA. "
                     "Apply it exactly; where it conflicts with what you remember, the rulebook wins.\n\n"
                     + rules_text(root))
    else:
        parts.append("Apply current Mexican CFDI 4.0, Complemento de Pagos 2.0 and IVA rules.\n")
    parts.append((task_dir / "instruction.txt").read_text(encoding="utf-8"))
    input_dir = task_dir / "input"
    files = sorted(input_dir.iterdir()) if input_dir.exists() else []
    if files:
        parts.append("Input files:\n")
        for path in files:
            parts.append(f"===== {path.name} =====\n{path.read_text(encoding='utf-8').rstrip()}\n===== end of {path.name} =====\n")
    return "\n".join(parts)
