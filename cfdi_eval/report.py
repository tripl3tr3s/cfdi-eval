"""Readable outputs of a run, rebuilt from samples.jsonl by every `run` (including a resumed one) and by `summarize`:

- transcripts/: one Markdown file per trial (settings, prompt link, reasoning, the full response, the fields graded
  wrong) and an index.
- pass_rate.svg and per_task.svg: pass rate with its 95% interval per model, and pass rate per model and task.

Plain files and static SVG only: they read the same in a browser, on GitHub, in CI artifacts or in a ZIP.
"""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

# Reference palette of the data-viz method (blue sequential ramp; recessive grid and text tokens).
_LIGHT = {"surface": "#fcfcfb", "text": "#0b0b0b", "muted": "#52514e", "grid": "#e4e3df", "bar": "#2a78d6"}
_DARK = {"surface": "#1a1a19", "text": "#f0efec", "muted": "#c3c2b7", "grid": "#3a3a37", "bar": "#3987e5"}
# Sequential blue, 100 to 700: pass rate 0% to 100%.
_RAMP = ("#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b")


def model_slug(model: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model)


def transcript_name(record: dict) -> str:
    return f"{model_slug(record['model'])}/{record['task']}.{record['condition']}.t{record['trial']}.md"


def _fence(text: str) -> str:
    """A code fence longer than any backtick run in the text, so the response is shown verbatim."""
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    return "`" * max(3, longest + 1)


def _cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")[:300]


def render_transcript(record: dict) -> str:
    grade = record.get("grade")
    usage = record.get("usage") or {}
    if record.get("error"):
        verdict = f"API error (not scored): {record['error']}"
    elif grade["parse_error"]:
        verdict = f"FAIL, no parsable answer: {grade['parse_error']}"
    else:
        verdict = f"{'PASS' if grade['passed'] else 'FAIL'}, {100 * grade['score']:.1f}% of graded fields correct"
    settings = record.get("settings") or {}
    lines = [
        f"# {record['model']} on {record['task']} ({record['condition']}), trial {record['trial']}", "",
        f"**Result:** {verdict}", "",
        "| | |", "|---|---|",
        f"| Model requested | `{record['model']}` |",
        f"| Model served | `{usage.get('resolved_model') or 'not reported'}` (provider: {record.get('provider') or 'n/a'}) |",
        f"| Condition | {record['condition']} ({'rulebook in the prompt' if record['condition'] == 'rules' else 'no rulebook'}) |",
        f"| Settings | reasoning effort {settings.get('reasoning_effort') or 'provider default'}, max tokens {settings.get('max_tokens', 'n/a')}, no sampling parameters sent |",
        f"| Date | {record.get('timestamp', 'n/a')} |",
        f"| Tokens | prompt {usage.get('prompt_tokens', 'n/a')}, completion {usage.get('completion_tokens', 'n/a')}"
        + (f", reasoning {usage['reasoning_tokens']}" if usage.get("reasoning_tokens") else "") + " |",
        f"| Cost | {_usd4(record.get('cost_usd'))} |",
        f"| Latency | {record.get('latency_s', 'n/a')} s, finish reason {record.get('finish_reason') or 'n/a'} |",
        f"| Prompt | [`prompts/{record['task']}.{record['condition']}.txt`](../../prompts/{record['task']}.{record['condition']}.txt) (sha256 `{(record.get('prompt_sha256') or '')[:12]}`) |",
        "",
    ]
    if grade and not grade["parse_error"]:
        wrong = [c for c in grade["checks"] if not c["ok"]]
        lines += [f"## Graded fields wrong ({len(wrong)} of {len(grade['checks'])})", ""]
        if wrong:
            lines += ["| Field | Expected | Given | Decides pass |", "|---|---|---|---|"]
            lines += [f"| `{_cell(c['path'])}` | {_cell(c['expected'])} | {_cell(c['got'])} | "
                      f"{'yes' if c['required'] else 'no (partial credit only)'} |" for c in wrong]
        else:
            lines.append("None.")
        lines.append("")
    reasoning = record.get("reasoning")
    lines += ["## Reasoning", ""]
    if reasoning:
        note = ("Claude returns a summary of its thinking, not the full chain of thought."
                if record.get("provider") == "anthropic" else "As returned by the provider.")
        fence = _fence(reasoning)
        lines += [note, "", f"{fence}text", reasoning, fence, ""]
    else:
        lines += ["Not returned by the provider (or recorded before the harness kept reasoning).", ""]
    response = record.get("response") or ""
    fence = _fence(response)
    lines += ["## Response (verbatim)", "", f"{fence}markdown", response, fence, ""]
    return "\n".join(lines)


def write_transcripts(out_dir: Path, rows: list[dict]) -> list[dict]:
    """Rewrites out_dir/transcripts from the samples: derived files, never edited by hand."""
    target = out_dir / "transcripts"
    if target.exists():
        shutil.rmtree(target)
    index = []
    for record in sorted(rows, key=lambda r: (r["model"], r["condition"], _task_order(r["task"]), r["trial"])):
        name = transcript_name(record)
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_transcript(record), encoding="utf-8")
        grade = record.get("grade")
        index.append({"model": record["model"], "condition": record["condition"], "task": record["task"],
                      "trial": record["trial"], "file": name,
                      "result": "error" if grade is None else ("pass" if grade["passed"] else "fail"),
                      "score": None if grade is None else grade["score"]})
    lines = [f"# Transcripts of run {out_dir.name}", "", "One file per trial, rebuilt from samples.jsonl.", "",
             "| Model | Condition | Task | Trial | Result | Score |", "|---|---|---|---|---|---|"]
    lines += [f"| {e['model']} | {e['condition']} | {e['task']} | {e['trial']} | [{e['result']}]({e['file']}) | "
              f"{_rate(e['score'])} |" for e in index]
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return index


def _usd4(value: float | None) -> str:
    return "n/a" if value is None else f"${value:.4f}"


def _task_order(task: str) -> int:
    return int(task[1:]) if task[1:].isdigit() else 999


# --------------------------------------------------------------------------- charts
def _svg_open(width: int, height: int, title: str) -> list[str]:
    css = (f".s{{fill:{_LIGHT['surface']}}}.t{{fill:{_LIGHT['text']}}}.m{{fill:{_LIGHT['muted']}}}"
           f".g{{stroke:{_LIGHT['grid']}}}.b{{fill:{_LIGHT['bar']}}}.w{{stroke:{_LIGHT['muted']}}}"
           f"@media (prefers-color-scheme: dark){{.s{{fill:{_DARK['surface']}}}.t{{fill:{_DARK['text']}}}"
           f".m{{fill:{_DARK['muted']}}}.g{{stroke:{_DARK['grid']}}}.b{{fill:{_DARK['bar']}}}.w{{stroke:{_DARK['muted']}}}}}")
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-size="12" role="img" '
            f'aria-label="{html.escape(title)}">', f"<style>{css}</style>",
            f'<rect class="s" width="{width}" height="{height}"/>',
            f'<text class="t" x="16" y="22" font-size="14" font-weight="600">{html.escape(title)}</text>']


def _rate(value: float | None) -> str:
    return "n/a" if value is None else f"{100 * value:.0f}%"


def pass_rate_svg(rows: list[dict], title: str) -> str:
    """Horizontal bars (pass rate) with the 95% task-bootstrap interval as a whisker; one row per entry."""
    label_w, plot_w, row_h, top = 300, 360, 26, 48
    height = top + row_h * len(rows) + 34
    width = label_w + plot_w + 70
    out = _svg_open(width, height, title)
    x0 = label_w

    def x(v: float) -> float:
        return x0 + plot_w * v

    for tick in (0, 0.25, 0.5, 0.75, 1.0):
        out.append(f'<line class="g" x1="{x(tick):.1f}" y1="{top - 6}" x2="{x(tick):.1f}" y2="{top + row_h * len(rows)}"/>')
        out.append(f'<text class="m" x="{x(tick):.1f}" y="{top + row_h * len(rows) + 16}" text-anchor="middle">{int(tick * 100)}%</text>')
    for i, r in enumerate(rows):
        y = top + i * row_h
        cy = y + row_h / 2
        out.append(f'<text class="t" x="{label_w - 10}" y="{cy + 4:.1f}" text-anchor="end">{html.escape(r["label"])}</text>')
        rate = r["rate"]
        if rate is None:
            out.append(f'<text class="m" x="{x0 + 4}" y="{cy + 4:.1f}">n/a</text>')
            continue
        tip = f'{r["label"]}: {_rate(rate)} (95% CI {_rate(r["lo"])} to {_rate(r["hi"])})'
        w = max(plot_w * rate, 0.0)
        out.append(f'<g><title>{html.escape(tip)}</title>'
                   f'<rect x="{x0}" y="{cy - 6:.1f}" width="{w:.1f}" height="12" rx="2" class="b"/>'
                   f'<rect x="{x0}" y="{y}" width="{plot_w}" height="{row_h}" fill="transparent"/></g>')
        if r["lo"] is not None and r["hi"] is not None:
            out.append(f'<line class="w" stroke-width="2" x1="{x(r["lo"]):.1f}" y1="{cy:.1f}" x2="{x(r["hi"]):.1f}" y2="{cy:.1f}"/>')
            for v in (r["lo"], r["hi"]):
                out.append(f'<line class="w" stroke-width="2" x1="{x(v):.1f}" y1="{cy - 5:.1f}" x2="{x(v):.1f}" y2="{cy + 5:.1f}"/>')
        out.append(f'<text class="t" x="{x(1.0) + 10:.1f}" y="{cy + 4:.1f}">{_rate(rate)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _ramp(rate: float) -> str:
    return _RAMP[min(len(_RAMP) - 1, int(round(rate * (len(_RAMP) - 1))))]


def per_task_svg(cells: list[dict], title: str) -> str:
    """Grid: one row per model and condition, one column per task, cell shade = pass rate, text = passed / n."""
    row_keys = sorted({(c["model"], c["condition"]) for c in cells})
    tasks = sorted({c["task"] for c in cells}, key=_task_order)
    label_w, cw, ch, top = 300, 54, 30, 64
    width, height = label_w + cw * len(tasks) + 20, top + ch * len(row_keys) + 52
    out = _svg_open(width, height, title)
    for j, task in enumerate(tasks):
        out.append(f'<text class="m" x="{label_w + j * cw + cw / 2:.1f}" y="{top - 10}" text-anchor="middle">{task}</text>')
    by_key = {(c["model"], c["condition"], c["task"]): c for c in cells}
    for i, (model, condition) in enumerate(row_keys):
        y = top + i * ch
        out.append(f'<text class="t" x="{label_w - 10}" y="{y + ch / 2 + 4:.1f}" text-anchor="end">'
                   f'{html.escape(model)} · {condition}</text>')
        for j, task in enumerate(tasks):
            c = by_key.get((model, condition, task))
            x = label_w + j * cw
            if c is None or not c["n"]:
                out.append(f'<rect x="{x + 1}" y="{y + 1}" width="{cw - 2}" height="{ch - 2}" rx="2" fill="none" class="g"/>')
                continue
            fill = _ramp(c["pass_rate"])
            ink = "#ffffff" if c["pass_rate"] >= 0.5 else "#0b0b0b"
            tip = f"{model} · {condition} · {task}: {c['passed']} of {c['n']} passed ({_rate(c['pass_rate'])})"
            out.append(f'<g><title>{html.escape(tip)}</title><rect x="{x + 1}" y="{y + 1}" width="{cw - 2}" '
                       f'height="{ch - 2}" rx="2" fill="{fill}"/><text x="{x + cw / 2:.1f}" y="{y + ch / 2 + 4:.1f}" '
                       f'text-anchor="middle" fill="{ink}">{c["passed"]}/{c["n"]}</text></g>')
    ly = top + ch * len(row_keys) + 18
    out.append(f'<text class="m" x="{label_w}" y="{ly + 10}">0%</text>')
    for k, color in enumerate(_RAMP):
        out.append(f'<rect x="{label_w + 24 + k * 22}" y="{ly}" width="20" height="12" rx="2" fill="{color}"/>')
    out.append(f'<text class="m" x="{label_w + 24 + len(_RAMP) * 22 + 4}" y="{ly + 10}">100% of trials passed</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def write_charts(out_dir: Path, summary: dict) -> list[str]:
    tiers = {t["tier"] for t in summary.get("by_tier", [])}
    source = summary["by_tier"] if len(tiers) > 1 else summary["overall"]
    rows = [{"label": f"{o['model']} · {o['condition']}" + (f" · {o['tier']}" if len(tiers) > 1 else ""),
             "rate": o["mean_pass_rate"], "lo": o["task_bootstrap_lo"], "hi": o["task_bootstrap_hi"]} for o in source]
    (out_dir / "pass_rate.svg").write_text(
        pass_rate_svg(rows, f"Run {summary['run_id']}: pass rate, mean over tasks, 95% interval"), encoding="utf-8")
    (out_dir / "per_task.svg").write_text(
        per_task_svg(summary["per_task"], f"Run {summary['run_id']}: trials passed per task"), encoding="utf-8")
    return ["pass_rate.svg", "per_task.svg"]


def versions_and_settings(records: list[dict]) -> tuple[list[str], list[str]]:
    versions = sorted({(r.get("usage") or {}).get("resolved_model") for r in records} - {None})
    settings = sorted({json.dumps(r["settings"], sort_keys=True) for r in records if r.get("settings")})
    return versions, settings


def select_transcripts(run_id: str, root: Path) -> Path:
    """Copy representative transcripts of a run into transcripts/<run_id>/ for the README: for every model,
    condition and task, the first failing trial (or the first trial if all passed), plus an index."""
    import os

    from .harness import load_samples, run_dir
    from .summary import summarize

    source = run_dir(run_id, root)
    summarize(run_id, root=root)  # transcripts in the run folder are current
    rows = list(load_samples(source / "samples.jsonl").values())
    groups: dict[tuple[str, str, str], list[dict]] = {}
    for r in rows:
        groups.setdefault((r["model"], r["condition"], r["task"]), []).append(r)
    target = root / "transcripts" / run_id
    if target.exists():
        shutil.rmtree(target)
    lines = [f"# Representative transcripts: run {run_id}", "",
             f"For every model, condition and task: the first failing trial, or the first trial when all passed. "
             f"Every trial is in `{os.path.relpath(source / 'transcripts', target)}/`.", "",
             "| Model | Condition | Task | Trial | Result | Wrong fields | File |", "|---|---|---|---|---|---|---|"]
    for (model, condition, task) in sorted(groups, key=lambda k: (k[0], k[1], _task_order(k[2]))):
        trials = sorted(groups[(model, condition, task)], key=lambda r: r["trial"])
        graded = [r for r in trials if r.get("grade")]
        failing = [r for r in graded if not r["grade"]["passed"]]
        pick = (failing or graded or trials)[0]
        name = transcript_name(pick)
        dest = target / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        prompts = os.path.relpath(source / "prompts", dest.parent)
        dest.write_text((source / "transcripts" / name).read_text(encoding="utf-8")
                        .replace("](../../prompts/", f"]({prompts}/"), encoding="utf-8")
        grade = pick.get("grade")
        result = "error" if grade is None else ("pass" if grade["passed"] else "fail")
        wrong = "n/a" if grade is None else str(sum(1 for c in grade["checks"] if not c["ok"]))
        lines.append(f"| {model} | {condition} | {task} | {pick['trial']} | {result} | {wrong} | [{name}]({name}) |")
    (target / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target
