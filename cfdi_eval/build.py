"""Regenerate every task input and every reference answer: `python -m cfdi_eval.build`."""

from __future__ import annotations

import json

from .prompt import ROOT
from .render import write_all
from .solver import SOLVERS


def write_references() -> None:
    out_dir = ROOT / "reference"
    out_dir.mkdir(exist_ok=True)
    for task, solve in SOLVERS.items():
        (out_dir / f"{task}.json").write_text(json.dumps(solve(), ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")


def main() -> None:
    write_all(ROOT)
    write_references()
    print(f"Wrote inputs for {len(SOLVERS)} tasks and reference answers to {ROOT / 'reference'}")


if __name__ == "__main__":
    main()
