"""Model harness: sends each task prompt to each model several times, grades every response, and writes
one JSON line per sample to results/raw/<run_id>/samples.jsonl (results/offline/<run_id> for mock-model runs).
Runs resume: samples already graded are skipped.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol

from graders import load_reference
from graders.tasks import grade

from .prompt import ROOT, build_prompt

CONDITIONS = ("rules", "norules")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"
RETRY_STATUS = {408, 409, 425, 429, 500, 502, 503, 504}
# OpenRouter sends open-weight models to third-party hosts, some of which serve quantized (fp4/fp8) copies that
# can score differently. Each open-weight model is pinned to its developer's own API, with no fallback, so every
# trial and every rerun hits the same weights. Checked on OpenRouter's endpoints list on 2026-11-04.
OPENROUTER_HOSTS = {
    "deepseek/deepseek-v4-pro-0813": "deepseek",
}


@dataclass(frozen=True)
class Sample:
    model: str
    task: str
    condition: str
    trial: int

    @property
    def key(self) -> str:
        return f"{self.model}|{self.task}|{self.condition}|{self.trial}"


@dataclass(frozen=True)
class Completion:
    text: str
    usage: dict
    cost_usd: float | None
    latency_s: float
    finish_reason: str | None
    provider: str | None
    error: str | None = None
    reasoning: str | None = None  # the model's reasoning as the provider returns it (a summary for Claude)


class Client(Protocol):
    def complete(self, sample: Sample, prompt: str) -> Completion: ...


# --------------------------------------------------------------------------- clients
def read_key(name: str, root: Path = ROOT) -> str:
    """A key from the environment, else from the .env file, else "". Never logged."""
    key = os.environ.get(name, "").strip()
    env_file = root / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            key_name, _, value = line.partition("=")
            if key_name.strip() == name:
                key = value.strip().strip('"').strip("'")
    return key


def load_api_key(root: Path = ROOT) -> str:
    key = read_key("OPENROUTER_API_KEY", root)
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not set (environment or .env). See .env.example.")
    return key


def is_anthropic_direct(model: str) -> bool:
    """Bare Anthropic ids (claude-opus-5-5) go to the Anthropic API; ids with a slash go to OpenRouter."""
    return "/" not in model and model.startswith("claude-")


# USD per million tokens: input, output, cache read. Cache writes cost 1.25x input (5-minute TTL) or 2x (1-hour).
# Anthropic first-party list prices as of 2026-10-06; Haiku 5.5 is the rate for prompts up to 100K tokens,
# which covers every prompt in this eval. Unknown models get no cost rather than a guess.
ANTHROPIC_PRICES = {
    "claude-fable-5-1": (10.00, 50.00, 0.25),
    "claude-fable-5": (10.00, 50.00, 1.00),
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-opus-5": (5.00, 25.00, 0.50),
    "claude-opus-4-8": (5.00, 25.00, 0.50),
    "claude-opus-4-7": (5.00, 25.00, 0.50),
    "claude-opus-4-6": (5.00, 25.00, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00, 0.20),
    "claude-sonnet-5": (2.00, 10.00, 0.20),
    "claude-sonnet-4-6": (3.00, 15.00, 0.30),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-haiku-4-5": (1.00, 5.00, 0.10),
}


# API default effort when output_config.effort is not sent, recorded in run_config.jsonl.
ANTHROPIC_DEFAULT_EFFORT = {"claude-opus-5-5": "medium", "claude-haiku-5-5": "medium", "claude-sonnet-5-5": "high",
                            "claude-fable-5-1": "high", "claude-opus-5": "high", "claude-sonnet-5": "high"}


def anthropic_cost(model: str, usage: dict) -> float | None:
    prices = ANTHROPIC_PRICES.get(model)
    if prices is None:
        return None
    inp, out, cache_read = prices
    total = (usage.get("input_tokens", 0) * inp + usage.get("output_tokens", 0) * out
             + usage.get("cache_read_input_tokens", 0) * cache_read
             + usage.get("cache_write_5m_tokens", 0) * inp * 1.25
             + usage.get("cache_write_1h_tokens", 0) * inp * 2.0)
    return total / 1_000_000


class AnthropicClient:
    """Messages API client using the official SDK (imported only when an Anthropic model is run).

    Same policy as OpenRouterClient: no sampling parameters and no `thinking` field, so each model runs at its
    API default (adaptive thinking is on by default on the 5.x models). `output_config.effort` is sent only when
    --reasoning-effort is given; note that the default effort differs by model (medium on Opus 5.5 and Haiku 5.5,
    high on Sonnet 5.5). The prompt is cached, so trials after the first read it at the cache rate; caching does
    not change the output. Server-side refusal fallbacks are deliberately NOT enabled: they would let a different
    model answer and the sample would be credited to the wrong model. A refusal is recorded as finish_reason
    "refusal" and graded like any other answer."""

    def __init__(self, api_key: str | None = None, *, max_tokens: int = 16000, reasoning_effort: str | None = None,
                 timeout_s: int = 900, max_retries: int = 5):
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover - depends on the environment
            raise SystemExit("The anthropic package is needed for Anthropic models: pip install -r requirements.txt") from exc
        self._anthropic = anthropic
        # With no key, the SDK resolves ANTHROPIC_AUTH_TOKEN or an `ant auth login` profile itself.
        self._client = anthropic.Anthropic(api_key=api_key or None, timeout=float(timeout_s), max_retries=max_retries)
        self.max_tokens = max_tokens
        self.reasoning_effort = reasoning_effort

    def _params(self, sample: Sample, prompt: str) -> dict:
        params: dict = {
            "model": sample.model,
            "max_tokens": self.max_tokens,
            "messages": [{"role": "user", "content": prompt}],
            # 1-hour TTL: trials of one prompt can be more than 5 minutes apart (see order_for_cache).
            "cache_control": {"type": "ephemeral", "ttl": "1h"},
        }
        if self.reasoning_effort:
            params["output_config"] = {"effort": self.reasoning_effort}
        # Adaptive thinking is always on for current Claude models; "summarized" only makes its summary visible
        # (the default "omitted" returns empty thinking text). It does not change how the model thinks.
        params["thinking"] = {"type": "adaptive", "display": "summarized"}
        return params

    def complete(self, sample: Sample, prompt: str) -> Completion:
        anthropic = self._anthropic
        started = time.monotonic()
        try:
            # Streaming avoids HTTP timeouts on long thinking; only the final message is used.
            with self._client.messages.stream(**self._params(sample, prompt)) as stream:
                message = stream.get_final_message()
        except anthropic.APIStatusError as exc:
            return Completion("", {}, None, time.monotonic() - started, None, "anthropic",
                              error=f"HTTP {exc.status_code}: {str(exc.message)[:500]}")
        except Exception as exc:  # connection, credentials, response validation: never crash the whole run
            return Completion("", {}, None, time.monotonic() - started, None, "anthropic",
                              error=f"{type(exc).__name__}: {str(exc)[:500]}")
        return parse_anthropic(message, sample.model, time.monotonic() - started)


def parse_anthropic(message, requested_model: str, latency_s: float) -> Completion:
    text = "".join(block.text for block in message.content if getattr(block, "type", None) == "text")
    thinking = "\n\n".join(getattr(block, "thinking", "") or "" for block in message.content
                             if getattr(block, "type", None) == "thinking").strip()
    raw = message.usage
    usage = {k: getattr(raw, k, None) or 0 for k in
             ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")}
    usage["prompt_tokens"] = (usage["input_tokens"] + usage["cache_read_input_tokens"]
                              + usage["cache_creation_input_tokens"])
    usage["completion_tokens"] = usage["output_tokens"]
    breakdown = getattr(raw, "cache_creation", None)
    write_5m = getattr(breakdown, "ephemeral_5m_input_tokens", None) or 0
    write_1h = getattr(breakdown, "ephemeral_1h_input_tokens", None) or 0
    if breakdown is None:  # no breakdown reported: assume the TTL this client requests
        write_1h = usage["cache_creation_input_tokens"]
    usage["cache_write_5m_tokens"], usage["cache_write_1h_tokens"] = write_5m, write_1h
    usage["resolved_model"] = getattr(message, "model", None) or requested_model
    return Completion(text=text, usage=usage, cost_usd=anthropic_cost(requested_model, usage), latency_s=latency_s,
                      finish_reason=message.stop_reason, provider="anthropic", reasoning=thinking or None)


def provider_of(model: str) -> str:
    return "anthropic" if is_anthropic_direct(model) else "openrouter"


class RoutingClient:
    """Sends each sample to the client for its model's provider. The caller builds only the clients the run
    needs, so a run with only OpenRouter models never needs the anthropic package or key, and vice versa."""

    def __init__(self, clients: dict[str, Client]):
        self._clients = dict(clients)

    def complete(self, sample: Sample, prompt: str) -> Completion:
        return self._clients[provider_of(sample.model)].complete(sample, prompt)


class OpenRouterClient:
    """Chat-completions client for OpenRouter. No sampling parameters are sent: several current models reject
    non-default temperature, so every model runs at its provider default."""

    def __init__(self, api_key: str, *, max_tokens: int = 16000, reasoning_effort: str | None = None,
                 timeout_s: int = 900, max_retries: int = 5):
        self._api_key = api_key
        self.max_tokens = max_tokens
        self.reasoning_effort = reasoning_effort
        self.timeout_s = timeout_s
        self.max_retries = max_retries

    def _body(self, sample: Sample, prompt: str) -> bytes:
        body: dict = {
            "model": sample.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": self.max_tokens,
            "usage": {"include": True},
        }
        if self.reasoning_effort:
            body["reasoning"] = {"effort": self.reasoning_effort}
        if sample.model in OPENROUTER_HOSTS:
            body["provider"] = {"order": [OPENROUTER_HOSTS[sample.model]], "allow_fallbacks": False}
        return json.dumps(body).encode("utf-8")

    def complete(self, sample: Sample, prompt: str) -> Completion:
        request = urllib.request.Request(OPENROUTER_URL, data=self._body(sample, prompt), method="POST", headers={
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "X-Title": "cfdi-eval",
        })
        started = time.monotonic()
        last_error = "unknown error"
        for attempt in range(self.max_retries + 1):
            try:
                with urllib.request.urlopen(request, timeout=self.timeout_s) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                return _parse_openrouter(payload, time.monotonic() - started)
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode("utf-8", errors="replace")[:500]
                last_error = f"HTTP {exc.code}: {detail}"
                if exc.code not in RETRY_STATUS:
                    break
            except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as exc:
                last_error = f"{type(exc).__name__}: {exc}"
            if attempt < self.max_retries:
                time.sleep(min(60.0, 2.0 * 2 ** attempt) + random.uniform(0, 1))
        return Completion("", {}, None, time.monotonic() - started, None, None, error=last_error)


def _parse_openrouter(payload: dict, latency_s: float) -> Completion:
    if "error" in payload and not payload.get("choices"):
        return Completion("", {}, None, latency_s, None, None, error=f"API error: {json.dumps(payload['error'])[:500]}")
    choices = payload.get("choices") or []
    if not choices:
        return Completion("", {}, None, latency_s, None, None, error="API returned no choices")
    message = choices[0].get("message") or {}
    usage = payload.get("usage") or {}
    cost = usage.get("cost")
    return Completion(
        text=message.get("content") or "",
        usage={k: usage.get(k) for k in ("prompt_tokens", "completion_tokens", "total_tokens") if k in usage}
        | ({"reasoning_tokens": usage["completion_tokens_details"].get("reasoning_tokens")}
           if isinstance(usage.get("completion_tokens_details"), dict) else {})
        | ({"resolved_model": payload["model"]} if isinstance(payload.get("model"), str) else {}),
        cost_usd=float(cost) if isinstance(cost, (int, float)) else None,
        latency_s=latency_s,
        finish_reason=choices[0].get("finish_reason"),
        provider=payload.get("provider"),
        reasoning=_openrouter_reasoning(message),
    )


def _openrouter_reasoning(message: dict) -> str | None:
    """OpenRouter returns reasoning as `reasoning` (text) and/or `reasoning_details` (text or summary entries);
    encrypted entries have no readable text and are skipped."""
    if isinstance(message.get("reasoning"), str) and message["reasoning"].strip():
        return message["reasoning"].strip()
    parts = []
    for detail in message.get("reasoning_details") or []:
        if isinstance(detail, dict):
            piece = detail.get("text") or detail.get("summary")
            if isinstance(piece, str) and piece.strip():
                parts.append(piece.strip())
    return "\n\n".join(parts) or None


def list_openrouter_models(filter_text: str = "") -> list[dict]:
    """Public model list (no key needed): id, context length and per-token prices."""
    with urllib.request.urlopen(OPENROUTER_MODELS_URL, timeout=60) as response:
        data = json.loads(response.read().decode("utf-8"))["data"]
    needle = filter_text.lower()
    return [{"id": m["id"], "context": m.get("context_length"), "prompt": m.get("pricing", {}).get("prompt"),
             "completion": m.get("pricing", {}).get("completion")}
            for m in data if needle in m["id"].lower()]


class MockClient:
    """Offline stand-in used to test the pipeline. `mock/reference` always answers with the reference;
    `mock/noisy` corrupts one value in about 40% of samples, deterministically per sample."""

    def complete(self, sample: Sample, prompt: str) -> Completion:
        reference = load_reference(sample.task)
        text = json.dumps(reference, ensure_ascii=False)
        if sample.model == "mock/noisy":
            rng = random.Random(sample.key)
            if rng.random() < 0.4:
                text = _corrupt(reference, rng)
        elif sample.model != "mock/reference":
            return Completion("", {}, None, 0.0, None, "mock", error=f"unknown mock model {sample.model}")
        response = f"Mock reasoning for {sample.task}.\n\n```json\n{text}\n```\n"
        tokens = len(prompt) // 4
        return Completion(response, {"prompt_tokens": tokens, "completion_tokens": len(response) // 4}, 0.0, 0.0,
                          "stop", "mock", reasoning=f"Mock reasoning summary for {sample.task}.")


def _corrupt(reference: dict, rng: random.Random) -> str:
    leaves: list[tuple[object, object]] = []

    def walk(node: object) -> None:
        items = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
        for key, value in items:
            if key == "alternatives":  # other valid answers: corrupting only these would change nothing
                continue
            if isinstance(value, (dict, list)):
                walk(value)
            elif key not in ("id", "step", "graded"):
                leaves.append((node, key))

    corrupted = json.loads(json.dumps(reference))
    walk(corrupted)
    container, key = rng.choice(leaves)
    container[key] = "WRONG"  # type: ignore[index]
    return json.dumps(corrupted, ensure_ascii=False)


# --------------------------------------------------------------------------- runner
def is_offline(models) -> bool:
    return all(m.startswith("mock/") for m in models)


def run_dir(run_id: str, root: Path = ROOT, *, offline: bool | None = None) -> Path:
    """results/raw/<run_id> for runs against real models, results/offline/<run_id> for mock-model pipeline checks,
    so offline outputs can never be mistaken for model results. offline=None finds an existing run in either."""
    live, mock = root / "results" / "raw" / run_id, root / "results" / "offline" / run_id
    if offline is None:
        return mock if mock.exists() and not live.exists() else live
    other = live if offline else mock
    if other.exists():
        raise SystemExit(f"Run id {run_id!r} already exists in {other.parent}; use a different --run-id.")
    return mock if offline else live


def load_samples(path: Path) -> dict[str, dict]:
    """Latest record per sample key; a record without an API error replaces one with an error."""
    records: dict[str, dict] = {}
    if not path.exists():
        return records
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        previous = records.get(record["key"])
        if previous is None or previous.get("error") or not record.get("error"):
            records[record["key"]] = record
    return records


def order_for_cache(todo: list[Sample]) -> tuple[list[Sample], list[Sample]]:
    """Splits pending samples into two phases so prompt caching works. Phase 1 holds the first pending trial of each
    prompt (model, task, condition) and writes the caches; phase 2 starts only after phase 1 finishes, so every
    later trial can read them. Phase 2 is ordered trial by trial, so each prompt is reused at regular intervals."""
    first: dict[tuple[str, str, str], Sample] = {}
    for sample in sorted(todo, key=lambda s: s.trial):
        first.setdefault((sample.model, sample.task, sample.condition), sample)
    warm = list(first.values())
    warm_keys = {s.key for s in warm}
    rest = sorted((s for s in todo if s.key not in warm_keys), key=lambda s: (s.trial, s.model, s.condition, s.task))
    return warm, rest


def check_resumable(samples: list[Sample], run_id: str, root: Path = ROOT, settings: dict | None = None) -> None:
    """Raises ValueError if an existing run with this id was made with different prompts or different generation
    settings. Called before anything is written for an invocation."""
    path = run_dir(run_id, root, offline=is_offline({s.model for s in samples})) / "samples.jsonl"
    prompts = {(task, condition): build_prompt(task, with_rules=condition == "rules", root=root)
               for task, condition in {(s.task, s.condition) for s in samples}}
    records = load_samples(path).values()
    _check_prompts_unchanged(run_id, records, prompts)
    _check_settings_unchanged(run_id, records, settings)


def _check_settings_unchanged(run_id: str, records, settings: dict | None) -> None:
    """A run must not mix generation settings (max tokens, reasoning effort): one run id, one configuration."""
    if settings is None:
        return
    differing = sorted({json.dumps(r["settings"], sort_keys=True) for r in records
                        if "settings" in r and r["settings"] != settings})
    if differing:
        raise ValueError(f"run {run_id!r} has samples made with other settings ({'; '.join(differing)}) than this "
                         f"invocation ({json.dumps(settings, sort_keys=True)}). Use a new --run-id.")


def _check_prompts_unchanged(run_id: str, records, prompts: dict[tuple[str, str], str]) -> None:
    """A resumed run must not mix task versions: every stored sample must have been made with the prompt this
    invocation would send for its task and condition."""
    current = {key: hashlib.sha256(text.encode("utf-8")).hexdigest() for key, text in prompts.items()}
    changed = sorted({(r["task"], r["condition"]) for r in records
                      if (r["task"], r["condition"]) in current
                      and r.get("prompt_sha256") != current[(r["task"], r["condition"])]})
    if changed:
        names = ", ".join(f"{t} {c}" for t, c in changed)
        raise ValueError(f"run {run_id!r} has samples made with a different prompt for {names}; "
                         "the tasks changed since. Use a new --run-id.")


def plan(models: list[str], tasks: list[str], conditions: list[str], trials: int) -> list[Sample]:
    return [Sample(m, t, c, i) for m in models for c in conditions for t in tasks for i in range(trials)]


def format_duration(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, minutes, secs = total // 3600, total % 3600 // 60, total % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


class Progress:
    """Running totals for one invocation of `run`: elapsed time, ETA, cost so far, outcome counts.
    ETA = wall-clock time per finished sample so far x samples left, so it already reflects concurrency."""

    def __init__(self, total: int, *, max_cost_usd: float | None = None, clock=time.monotonic):
        self.total, self.max_cost_usd, self._clock = total, max_cost_usd, clock
        self.started = clock()
        self.done = self.passed = self.failed = self.errors = self.unpriced = 0
        self.cost_usd = 0.0
        self.prompt_tokens = self.cache_read_tokens = 0

    def add(self, record: dict) -> None:
        self.done += 1
        if record.get("error"):
            self.errors += 1
        elif record["grade"]["passed"]:
            self.passed += 1
        else:
            self.failed += 1
        usage = record.get("usage") or {}
        self.prompt_tokens += usage.get("prompt_tokens") or 0
        self.cache_read_tokens += usage.get("cache_read_input_tokens") or 0
        if isinstance(record.get("cost_usd"), (int, float)):
            self.cost_usd += record["cost_usd"]
        elif not record.get("error"):
            self.unpriced += 1

    @property
    def over_budget(self) -> bool:
        return self.max_cost_usd is not None and self.cost_usd >= self.max_cost_usd

    def line(self) -> str:
        elapsed = self._clock() - self.started
        eta = format_duration(elapsed / self.done * (self.total - self.done)) if self.done else "estimating"
        cost = f"${self.cost_usd:.4f}" + ("+?" if self.unpriced else "")
        if self.max_cost_usd is not None:
            cost += f"/${self.max_cost_usd:.2f}"
        return (f"elapsed {format_duration(elapsed)} | ETA {eta} | cost {cost} | "
                f"pass {self.passed} fail {self.failed} err {self.errors}")


def run(samples: list[Sample], client: Client, run_id: str, *, concurrency: int = 4, root: Path = ROOT,
        log=print, max_cost_usd: float | None = None, clock=time.monotonic, settings: dict | None = None) -> Path:
    """Runs and grades the samples not yet done. Stops starting new samples once the cost of this invocation
    reaches max_cost_usd, or on Ctrl-C; samples already written are kept, and rerunning the same command resumes."""
    out_dir = run_dir(run_id, root, offline=is_offline(s.model for s in samples))
    out_dir.mkdir(parents=True, exist_ok=True)
    samples_path = out_dir / "samples.jsonl"
    existing = load_samples(samples_path)
    prompts = {(task, condition): build_prompt(task, with_rules=condition == "rules", root=root)
               for task, condition in {(s.task, s.condition) for s in samples}}
    _check_prompts_unchanged(run_id, existing.values(), prompts)
    _check_settings_unchanged(run_id, existing.values(), settings)
    done = {k for k, r in existing.items() if not r.get("error")}
    todo = [s for s in samples if s.key not in done]
    log(f"{len(samples)} samples planned, {len(samples) - len(todo)} already done, {len(todo)} to run")

    prompt_dir = out_dir / "prompts"
    prompt_dir.mkdir(exist_ok=True)
    for (task, condition), text in prompts.items():
        (prompt_dir / f"{task}.{condition}.txt").write_text(text, encoding="utf-8")

    lock = threading.Lock()

    def one(sample: Sample) -> dict:
        prompt = prompts[(sample.task, sample.condition)]
        completion = client.complete(sample, prompt)
        record = {
            "key": sample.key, "run_id": run_id, "model": sample.model, "task": sample.task,
            "condition": sample.condition, "trial": sample.trial,
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "response": completion.text, "reasoning": completion.reasoning, "usage": completion.usage, "cost_usd": completion.cost_usd,
            "latency_s": round(completion.latency_s, 2), "finish_reason": completion.finish_reason,
            "provider": completion.provider, "error": completion.error,
            **({"settings": settings} if settings is not None else {}),
            "grade": None if completion.error else grade(sample.task, completion.text,
                                                         load_reference(sample.task)).to_dict(),
        }
        with lock, samples_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    progress = Progress(len(todo), max_cost_usd=max_cost_usd, clock=clock)
    workers = max(1, concurrency)
    pool = ThreadPoolExecutor(max_workers=workers)
    phases = order_for_cache(todo)
    queue: list[Sample] = []
    futures: set = set()  # samples submitted and not yet finished; at most `workers` at a time
    stopped = False

    def not_started(after) -> int:
        later = phases[phases.index(after) + 1:] if after in phases else phases
        return len(queue) + sum(len(p) for p in later)

    try:
        for phase in phases:
            if stopped or not phase:
                continue
            queue = list(phase)
            while queue or futures:
                # Submit only as workers free up, so nothing new starts once the cost limit is reached.
                while queue and not stopped and len(futures) < workers:
                    futures.add(pool.submit(one, queue.pop(0)))
                if not futures:
                    break
                finished, futures = wait(futures, return_when=FIRST_COMPLETED)
                for future in finished:
                    record = future.result()
                    progress.add(record)
                    status = "ERROR " + record["error"][:60] if record["error"] else (
                        "pass" if record["grade"]["passed"] else f"fail {record['grade']['score']:.2f}")
                    log(f"[{progress.done}/{len(todo)}] {record['model']} {record['task']} {record['condition']} "
                        f"t{record['trial']}: {status} | {progress.line()}")
                    if progress.over_budget and not stopped:
                        stopped = True
                        cancelled = not_started(phase)
                        queue = []
                        log(f"Cost limit ${max_cost_usd:.2f} reached: {cancelled} samples not started; "
                            f"samples already running will finish. Rerun the same command to resume.")
    except KeyboardInterrupt:
        pending = len(queue) + sum(f.cancel() for f in futures)
        log(f"\nInterrupted after {progress.done} graded samples; {pending} not started. Waiting for samples "
            f"already running (Ctrl-C again to quit now and drop them). Rerun the same command to resume.")
        try:
            pool.shutdown(wait=True, cancel_futures=True)
        except KeyboardInterrupt:
            os._exit(130)  # hard exit: worker threads are not joined; their samples are rerun on resume
        raise SystemExit(130)
    except BaseException:
        # An unexpected error in one sample (for example a grader bug) must not leave queued paid calls running.
        for f in futures:
            f.cancel()
        pool.shutdown(wait=False, cancel_futures=True)
        raise
    pool.shutdown(wait=True)
    log(f"Done: {progress.done} of {len(todo)} samples | {progress.line()}")
    if progress.prompt_tokens and progress.cache_read_tokens:
        log(f"Prompt cache: {100 * progress.cache_read_tokens / progress.prompt_tokens:.0f}% of prompt tokens "
            f"read from cache")
    return samples_path
