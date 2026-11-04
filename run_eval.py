"""Run the CFDI eval.

Examples:
  python run_eval.py models claude                         # list OpenRouter model ids matching "claude"
  python run_eval.py prompt T4                             # print the exact prompt for a task
  python run_eval.py run --models mock/noisy --run-id demo # offline end-to-end test, no API key needed
  python run_eval.py run --models <id>,<id> --trials 5 --conditions rules,norules --run-id full-1
  python run_eval.py run --models claude-opus-5-5,openai/gpt-5 --run-id mixed  # bare claude-* ids use the Anthropic API
  python run_eval.py summarize --run-id full-1             # regrade; rewrite summary, charts and transcripts
  python run_eval.py transcripts --run-id full-1           # copy representative transcripts to transcripts/full-1/
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cfdi_eval.harness import (ANTHROPIC_DEFAULT_EFFORT, CONDITIONS, OPENROUTER_HOSTS, check_resumable, AnthropicClient, MockClient, OpenRouterClient, RoutingClient,
                               list_openrouter_models, load_api_key, plan, provider_of, read_key, run, run_dir,
                               is_offline)
from cfdi_eval.prompt import build_prompt
from cfdi_eval.render import TASK_DIRS
from cfdi_eval.summary import summarize


def _csv(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="run models on tasks, grade every response, write a summary")
    p_run.add_argument("--models", type=_csv, required=True, help="comma-separated model ids: OpenRouter ids (vendor/model), bare Anthropic ids (claude-opus-5-5, sent to the Anthropic API), or mock/reference, mock/noisy")
    p_run.add_argument("--tasks", type=_csv, default=list(TASK_DIRS))
    p_run.add_argument("--conditions", type=_csv, default=["norules", "rules"],
                       help="norules (main score, no rulebook), rules (upper bound, rulebook in the prompt)")
    p_run.add_argument("--trials", type=int, default=5)
    p_run.add_argument("--run-id", required=True)
    p_run.add_argument("--concurrency", type=int, default=4)
    p_run.add_argument("--max-tokens", type=int, default=32000)
    p_run.add_argument("--reasoning-effort", choices=["low", "medium", "high", "xhigh", "max"], default=None,
                       help="OpenRouter: unified reasoning.effort; Anthropic: output_config.effort "
                            "(xhigh and max are Anthropic-only). Omitted by default")
    p_run.add_argument("--max-cost", type=float, default=None, metavar="USD",
                       help="stop starting new samples once this invocation has spent this much; samples already running "
                            "still finish, so spend can exceed it by up to --concurrency samples. Rerun to resume")
    p_run.add_argument("--k", type=int, default=None, help="k for pass@k and pass^k (default: trials)")

    p_sum = sub.add_parser("summarize", help="regrade an existing run and rewrite its summary")
    p_sum.add_argument("--run-id", required=True)
    p_sum.add_argument("--k", type=int, default=None)

    p_models = sub.add_parser("models", help="list OpenRouter model ids (public endpoint, no key needed)")
    p_models.add_argument("filter", nargs="?", default="")

    p_tr = sub.add_parser("transcripts", help="copy representative transcripts of a run into transcripts/<run_id>/")
    p_tr.add_argument("--run-id", required=True)

    p_prompt = sub.add_parser("prompt", help="print the prompt a model receives")
    p_prompt.add_argument("task", choices=list(TASK_DIRS))
    p_prompt.add_argument("--no-rules", action="store_true")

    args = parser.parse_args(argv)

    if args.command == "models":
        for m in list_openrouter_models(args.filter):
            print(f"{m['id']}\tcontext={m['context']}\tprompt=${m['prompt']}/tok\tcompletion=${m['completion']}/tok")
        return 0
    if args.command == "prompt":
        print(build_prompt(args.task, with_rules=not args.no_rules))
        return 0
    if args.command == "transcripts":
        from cfdi_eval.report import select_transcripts
        from cfdi_eval.prompt import ROOT
        print(f"Wrote {select_transcripts(args.run_id, ROOT) / 'README.md'}")
        return 0
    if args.command == "summarize":
        _print_overall(summarize(args.run_id, k=args.k))
        return 0

    unknown = [t for t in args.tasks if t not in TASK_DIRS] + [c for c in args.conditions if c not in CONDITIONS]
    if unknown:
        parser.error(f"unknown task or condition: {', '.join(unknown)}")
    mock = [m for m in args.models if m.startswith("mock/")]
    if mock and len(mock) != len(args.models):
        parser.error("do not mix mock and real models in one run")
    client = MockClient() if mock else _real_client(args)
    samples = plan(args.models, args.tasks, args.conditions, args.trials)
    settings = {"max_tokens": args.max_tokens, "reasoning_effort": args.reasoning_effort}
    try:
        check_resumable(samples, args.run_id, settings=settings)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    _write_run_config(args)
    path = run(samples, client, args.run_id, concurrency=args.concurrency, max_cost_usd=args.max_cost,
               settings=settings)
    summary = summarize(args.run_id, k=args.k or args.trials)
    _print_overall(summary)
    print(f"\nSamples: {path}\nSummary: {path.parent / 'summary.md'}")
    return 0


def _write_run_config(args) -> None:
    """Settings of every invocation of a run, appended so resumed runs keep their history."""
    import json
    import platform
    from datetime import datetime, timezone
    from importlib import metadata

    def version(package: str) -> str | None:
        try:
            return metadata.version(package)
        except metadata.PackageNotFoundError:
            return None

    config = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "models": args.models, "providers": {m: provider_of(m) for m in args.models},
        "openrouter_hosts": {m: OPENROUTER_HOSTS[m] for m in args.models if m in OPENROUTER_HOSTS},
        "tasks": args.tasks, "conditions": args.conditions, "trials": args.trials,
        "max_tokens": args.max_tokens, "reasoning_effort": args.reasoning_effort, "max_cost_usd": args.max_cost,
        "effective_effort": {m: args.reasoning_effort or ANTHROPIC_DEFAULT_EFFORT.get(m, "provider default")
                             for m in args.models if provider_of(m) == "anthropic"},
        "sampling_parameters": "none sent (provider defaults)", "concurrency": args.concurrency,
        "python": platform.python_version(), "anthropic_sdk": version("anthropic"), **git_state(),
    }
    out = run_dir(args.run_id, offline=is_offline(args.models))
    out.mkdir(parents=True, exist_ok=True)
    with (out / "run_config.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(config) + "\n")


def git_state() -> dict:
    """The commit the run used, and whether code or tasks had uncommitted changes (results/ is ignored)."""
    import subprocess

    def git(*cmd: str) -> str | None:
        try:
            done = subprocess.run(["git", *cmd], cwd=Path(__file__).resolve().parent, capture_output=True,
                                  text=True, timeout=10, check=True)
        except (OSError, subprocess.SubprocessError):
            return None
        return done.stdout

    commit = git("rev-parse", "HEAD")
    status = git("status", "--porcelain", "--", ".", ":(exclude)results")
    return {"git_commit": commit.strip() if commit else None,
            "git_dirty": None if status is None else bool(status.strip())}


def _real_client(args) -> RoutingClient:
    providers = {provider_of(m) for m in args.models}
    clients = {}
    if "openrouter" in providers:
        if args.reasoning_effort in ("xhigh", "max"):
            raise SystemExit(f"--reasoning-effort {args.reasoning_effort} is only supported for Anthropic models")
        clients["openrouter"] = OpenRouterClient(load_api_key(), max_tokens=args.max_tokens,
                                                 reasoning_effort=args.reasoning_effort)
    if "anthropic" in providers:
        if args.reasoning_effort is None:
            print("Note: no --reasoning-effort given, so each Claude model runs at its own default effort "
                  "(medium on Opus 5.5, high on Sonnet 5.5). For a fair comparison pass the same level for all, "
                  "e.g. --reasoning-effort high.", file=sys.stderr)
        clients["anthropic"] = AnthropicClient(read_key("ANTHROPIC_API_KEY"), max_tokens=args.max_tokens,
                                               reasoning_effort=args.reasoning_effort)
    return RoutingClient(clients)


def _print_overall(summary: dict) -> None:
    for o in summary["overall"]:
        rate = "n/a" if o["mean_pass_rate"] is None else f"{100 * o['mean_pass_rate']:.0f}%"
        cost = "n/a" if o["cost_usd"] is None else f"${o['cost_usd']:.2f}"
        print(f"{o['model']} [{o['condition']}]: pass rate {rate} over {o['tasks']} tasks, "
              f"{o['samples']} samples, {o['errors']} API errors, cost {cost}")


if __name__ == "__main__":
    sys.exit(main())
