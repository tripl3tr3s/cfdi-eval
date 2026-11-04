"""Summarize a run: regrade every sample with the current graders, then write summary.json, summary.md,
per_task.csv and failures.csv next to samples.jsonl."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from graders import load_reference
from graders.tasks import grade

from .harness import load_samples, run_dir
from .prompt import ROOT
from .report import versions_and_settings, write_charts, write_transcripts
from .stats import pass_at_k, pass_hat_k, task_bootstrap_interval, wilson_interval

# Baseline tasks separate smaller models; frontier tasks were built after frontier models passed the baseline.
TIERS = {"baseline": ("T1", "T2", "T3", "T4", "T5", "T6", "T7"), "frontier": ("T8", "T9", "T10", "T11", "T12")}


def tier_of(task: str) -> str:
    return next(name for name, tasks in TIERS.items() if task in tasks)


def _regrade(records: dict[str, dict]) -> list[dict]:
    out = []
    for record in records.values():
        if record.get("error"):
            out.append({**record, "grade": None})
        else:
            out.append({**record, "grade": grade(record["task"], record["response"],
                                                 load_reference(record["task"])).to_dict()})
    return out


def _cell(rows: list[dict], k_target: int | None) -> dict:
    graded = [r for r in rows if r["grade"] is not None]
    n = len(graded)
    c = sum(r["grade"]["passed"] for r in graded)
    k = min(k_target or n, n) if n else 0
    lo, hi = wilson_interval(c, n)
    costs = [r["cost_usd"] for r in graded if r.get("cost_usd") is not None]
    tokens = [(r.get("usage") or {}).get("completion_tokens") for r in graded]
    tokens = [t for t in tokens if isinstance(t, int)]
    return {
        "n": n, "passed": c, "errors": len(rows) - n,
        "pass_rate": c / n if n else None, "wilson_lo": lo, "wilson_hi": hi,
        "k": k, "pass_at_k": pass_at_k(n, c, k) if n else None, "pass_hat_k": pass_hat_k(n, c, k) if n else None,
        "mean_score": sum(r["grade"]["score"] for r in graded) / n if n else None,
        "parse_errors": sum(1 for r in graded if r["grade"]["parse_error"]),
        "truncated": sum(1 for r in graded if r.get("finish_reason") == "length"),
        "cost_usd": sum(costs) if costs else None,
        "mean_completion_tokens": sum(tokens) / len(tokens) if tokens else None,
        "mean_latency_s": sum(r.get("latency_s") or 0 for r in graded) / n if n else None,
    }


def summarize(run_id: str, *, k: int | None = None, root: Path = ROOT) -> dict:
    out_dir = run_dir(run_id, root)
    rows = _regrade(load_samples(out_dir / "samples.jsonl"))
    groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["model"], r["condition"], r["task"])].append(r)

    per_task = []
    for (model, condition, task), items in sorted(groups.items()):
        per_task.append({"model": model, "condition": condition, "task": task, "tier": tier_of(task), **_cell(items, k)})

    overall = _aggregate(per_task, lambda c: (c["model"], c["condition"]))
    for o in overall:  # what the guide's results table asks for: version, settings, cost of one full run
        records = [r for r in rows if (r["model"], r["condition"]) == (o["model"], o["condition"])]
        o["versions"], o["settings"] = versions_and_settings(records)
        o["cost_per_full_run_usd"] = (o["cost_usd"] / o["trials_per_task"]
                                      if o["cost_usd"] is not None and o["trials_per_task"] else None)
    by_tier = _aggregate(per_task, lambda c: (c["model"], c["condition"], tier_of(c["task"])))

    failures = []
    for r in rows:
        if r["grade"] is None:
            failures.append({"model": r["model"], "task": r["task"], "condition": r["condition"],
                             "trial": r["trial"], "kind": "api_error", "detail": (r.get("error") or "")[:200]})
        elif not r["grade"]["passed"]:
            detail = r["grade"]["parse_error"] or "; ".join(
                f"{c['path']} expected {c['expected']} got {c['got']}"
                for c in r["grade"]["checks"] if not c["ok"] and c["required"])
            failures.append({"model": r["model"], "task": r["task"], "condition": r["condition"],
                             "trial": r["trial"], "kind": "parse_error" if r["grade"]["parse_error"] else "wrong",
                             "detail": detail})
    field_failures = Counter(
        (r["model"], r["condition"], r["task"], c["path"])
        for r in rows if r["grade"] for c in r["grade"]["checks"] if not c["ok"])

    summary = {"run_id": run_id, "overall": overall, "by_tier": by_tier, "per_task": per_task,
               "top_failed_fields": [{"model": m, "condition": cd, "task": t, "field": f, "count": n}
                                     for (m, cd, t, f), n in field_failures.most_common(40)]}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _write_csv(out_dir / "per_task.csv", per_task)
    _write_csv(out_dir / "failures.csv", failures)
    write_charts(out_dir, summary)
    write_transcripts(out_dir, rows)
    (out_dir / "summary.md").write_text(render_markdown(summary), encoding="utf-8")
    return summary


def _aggregate(per_task: list[dict], key_of) -> list[dict]:
    """Mean over tasks of the per-task cells sharing a key (model, condition[, tier])."""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for cell in per_task:
        groups[key_of(cell)].append(cell)
    fields = ("model", "condition", "tier")
    out = []
    for key, cells in sorted(groups.items()):
        scored = [c for c in cells if c["n"]]
        rates = [c["pass_rate"] for c in scored]
        lo, hi = task_bootstrap_interval(rates)
        costs = [c["cost_usd"] for c in cells if c["cost_usd"] is not None]
        n_samples = sum(c["n"] for c in cells)
        out.append({
            **dict(zip(fields, key)), "tasks": len(scored),
            "trials_per_task": min((c["n"] for c in scored), default=0),
            "mean_pass_rate": sum(rates) / len(rates) if rates else None,
            "task_bootstrap_lo": lo, "task_bootstrap_hi": hi,
            "k": min((c["k"] for c in scored), default=0),
            "mean_pass_at_k": sum(c["pass_at_k"] for c in scored) / len(scored) if scored else None,
            "mean_pass_hat_k": sum(c["pass_hat_k"] for c in scored) / len(scored) if scored else None,
            "mean_score": sum(c["mean_score"] for c in scored) / len(scored) if scored else None,
            "samples": n_samples, "errors": sum(c["errors"] for c in cells),
            "parse_errors": sum(c["parse_errors"] for c in cells),
            "truncated": sum(c["truncated"] for c in cells),
            "cost_usd": sum(costs) if costs else None,
            "cost_per_sample_usd": sum(costs) / n_samples if costs and n_samples else None,
        })

    return out


def _write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        if not rows:
            fh.write("")
            return
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _model_cell(o: dict) -> str:
    served = ", ".join(v for v in o.get("versions", []) if v != o["model"])
    settings = "; ".join(
        ", ".join(f"{k} {v}" for k, v in json.loads(s).items() if v is not None) or "provider defaults"
        for s in o.get("settings", []))
    extra = "; ".join(x for x in (f"served {served}" if served else "", settings) if x)
    return f"{o['model']} ({extra})" if extra else o["model"]


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{100 * value:.0f}%"


def _usd(value: float | None) -> str:
    return "n/a" if value is None else f"${value:.2f}"


def render_markdown(summary: dict) -> str:
    lines = [f"# Run {summary['run_id']}", "",
             "Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). "
             "pass@k and pass^k are unbiased estimates per task, averaged over tasks.", "",
             "Cost per full run is the cost of one trial of every task in the run; Total is every trial.", "",
             "| Model (version served, settings) | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k "
             "| Mean score | Errors | Cost per full run | Total cost |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for o in summary["overall"]:
        lines.append(
            f"| {_model_cell(o)} | {o['condition']} | {o['trials_per_task']} | {_pct(o['mean_pass_rate'])} "
            f"({_pct(o['task_bootstrap_lo'])} to {_pct(o['task_bootstrap_hi'])}) | {_pct(o['mean_pass_at_k'])} | "
            f"{_pct(o['mean_pass_hat_k'])} | {o['k']} | {_pct(o['mean_score'])} | {o['errors']} | "
            f"{_usd(o.get('cost_per_full_run_usd'))} | {_usd(o['cost_usd'])} |")
    lines += ["", "![Pass rate per model with 95% interval](pass_rate.svg)", "",
              "![Trials passed per model and task](per_task.svg)", "",
              "Transcripts of every trial: [transcripts/index.md](transcripts/index.md)."]
    if len({t["tier"] for t in summary.get("by_tier", [])}) > 1:
        lines += ["", "## By tier", "", "Baseline: " + ", ".join(TIERS["baseline"]) + ". Frontier: "
                  + ", ".join(TIERS["frontier"]) + ".", "",
                  "| Model | Condition | Tier | Tasks | Pass rate (95% CI) | pass^k | Mean score | Cost |",
                  "|---|---|---|---|---|---|---|---|"]
        for o in summary["by_tier"]:
            lines.append(
                f"| {o['model']} | {o['condition']} | {o['tier']} | {o['tasks']} | {_pct(o['mean_pass_rate'])} "
                f"({_pct(o['task_bootstrap_lo'])} to {_pct(o['task_bootstrap_hi'])}) | {_pct(o['mean_pass_hat_k'])} | "
                f"{_pct(o['mean_score'])} | {_usd(o['cost_usd'])} |")
    lines += ["", "## Per task", "",
              "| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |",
              "|---|---|---|---|---|---|---|---|---|"]
    for c in summary["per_task"]:
        lines.append(
            f"| {c['model']} | {c['condition']} | {c['task']} | {c['passed']} / {c['n']} | {_pct(c['pass_rate'])} "
            f"({_pct(c['wilson_lo'])} to {_pct(c['wilson_hi'])}) | {_pct(c['pass_hat_k'])} | {_pct(c['mean_score'])} | "
            f"{c['parse_errors']} | {c['truncated']} |")
    lines += ["", "## Most-failed fields", "", "| Model | Condition | Task | Field | Failures |", "|---|---|---|---|---|"]
    for f in summary["top_failed_fields"]:
        lines.append(f"| {f['model']} | {f['condition']} | {f['task']} | {f['field']} | {f['count']} |")
    return "\n".join(lines) + "\n"
