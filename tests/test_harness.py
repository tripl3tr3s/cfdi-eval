"""Harness and statistics: unbiased estimators, OpenRouter parsing and retries, and a full offline run."""

from __future__ import annotations

import io
import json
import shutil
import time
import urllib.error

import pytest

from cfdi_eval import harness
from cfdi_eval.harness import MockClient, check_resumable, OpenRouterClient, Sample, load_samples, plan, run
from cfdi_eval.prompt import ROOT
from cfdi_eval.stats import pass_at_k, pass_hat_k, task_bootstrap_interval, wilson_interval
from cfdi_eval.summary import summarize


# --------------------------------------------------------------------------- statistics
def test_wilson_known_values():
    lo, hi = wilson_interval(5, 5)
    assert lo == pytest.approx(0.5655, abs=1e-4) and hi == 1.0
    lo, hi = wilson_interval(0, 5)
    assert lo == 0.0 and hi == pytest.approx(0.4345, abs=1e-4)
    assert wilson_interval(0, 0) == (0.0, 1.0)


def test_pass_at_k_and_pass_hat_k():
    assert pass_at_k(5, 0, 1) == 0.0
    assert pass_at_k(5, 1, 5) == 1.0
    assert pass_at_k(5, 2, 1) == pytest.approx(0.4)
    assert pass_hat_k(5, 5, 5) == 1.0
    assert pass_hat_k(5, 4, 5) == 0.0
    assert pass_hat_k(5, 4, 3) == pytest.approx(4 / 10)  # C(4,3) / C(5,3)
    with pytest.raises(ValueError):
        pass_hat_k(5, 6, 1)


def test_task_bootstrap_brackets_the_mean():
    lo, hi = task_bootstrap_interval([0.0, 0.2, 0.6, 1.0, 1.0, 0.4, 0.8])
    assert lo <= sum([0.0, 0.2, 0.6, 1.0, 1.0, 0.4, 0.8]) / 7 <= hi
    assert task_bootstrap_interval([1.0, 1.0]) == (1.0, 1.0)


# --------------------------------------------------------------------------- OpenRouter client
class _Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _payload(text="```json\n{}\n```"):
    return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}], "provider": "Anthropic",
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15, "cost": 0.0012,
                      "completion_tokens_details": {"reasoning_tokens": 3}}}


def test_openrouter_parses_text_usage_and_cost(monkeypatch):
    sent = {}

    def fake_urlopen(request, timeout):
        sent["body"] = json.loads(request.data)
        sent["auth"] = request.get_header("Authorization")
        return _Response(json.dumps(_payload()).encode())

    monkeypatch.setattr(harness.urllib.request, "urlopen", fake_urlopen)
    client = OpenRouterClient("test-key", max_tokens=123, reasoning_effort="high")
    out = client.complete(Sample("vendor/model", "T1", "rules", 0), "hello")
    assert out.error is None and out.text.startswith("```json")
    assert out.cost_usd == pytest.approx(0.0012) and out.usage["reasoning_tokens"] == 3
    assert sent["body"]["max_tokens"] == 123 and sent["body"]["reasoning"] == {"effort": "high"}
    assert "temperature" not in sent["body"] and sent["auth"] == "Bearer test-key"
    assert "provider" not in sent["body"]  # closed models are served by their vendor; no pin needed


def test_openrouter_pins_open_weight_hosts():
    """Open-weight models must go to one full-precision host, never a fallback (quantized copies score differently)."""
    pinned = "deepseek/deepseek-v4-pro-0813"
    assert pinned in harness.OPENROUTER_HOSTS
    body = json.loads(OpenRouterClient("k")._body(Sample(pinned, "T8", "norules", 0), "p"))
    assert body["provider"] == {"order": [harness.OPENROUTER_HOSTS[pinned]], "allow_fallbacks": False}


def test_openrouter_retries_then_succeeds(monkeypatch):
    calls = []

    def fake_urlopen(request, timeout):
        calls.append(1)
        if len(calls) < 3:
            raise urllib.error.HTTPError(request.full_url, 429, "rate limited", {}, io.BytesIO(b"slow down"))
        return _Response(json.dumps(_payload("ok")).encode())

    monkeypatch.setattr(harness.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(harness.time, "sleep", lambda s: None)
    out = OpenRouterClient("k").complete(Sample("m", "T1", "rules", 0), "p")
    assert out.text == "ok" and len(calls) == 3


def test_openrouter_does_not_retry_client_errors(monkeypatch):
    calls = []

    def fake_urlopen(request, timeout):
        calls.append(1)
        raise urllib.error.HTTPError(request.full_url, 400, "bad", {}, io.BytesIO(b"invalid model"))

    monkeypatch.setattr(harness.urllib.request, "urlopen", fake_urlopen)
    out = OpenRouterClient("k").complete(Sample("m", "T1", "rules", 0), "p")
    assert out.error.startswith("HTTP 400") and len(calls) == 1


def test_openrouter_error_payload_is_an_error():
    out = harness._parse_openrouter({"error": {"message": "no provider"}}, 0.1)
    assert out.error and out.text == ""


# --------------------------------------------------------------------------- offline end-to-end run
@pytest.fixture
def sandbox(tmp_path):
    shutil.copytree(ROOT / "rulebook", tmp_path / "rulebook")
    shutil.copytree(ROOT / "tasks", tmp_path / "tasks")
    return tmp_path


def test_mock_run_end_to_end_and_resume(sandbox):
    samples = plan(["mock/reference", "mock/noisy"], ["T1", "T4", "T7"], ["rules", "norules"], 3)
    path = run(samples, MockClient(), "t", concurrency=3, root=sandbox, log=lambda *_: None)
    records = load_samples(path)
    assert len(records) == len(samples) == 36
    assert all(r["grade"]["passed"] for r in records.values() if r["model"] == "mock/reference")
    assert any(not r["grade"]["passed"] for r in records.values() if r["model"] == "mock/noisy")
    assert (path.parent / "prompts" / "T4.norules.txt").exists()

    lines_before = path.read_text().count("\n")
    run(samples, MockClient(), "t", root=sandbox, log=lambda *_: None)
    assert path.read_text().count("\n") == lines_before  # nothing re-run

    summary = summarize("t", root=sandbox)
    ref = next(o for o in summary["overall"] if o["model"] == "mock/reference" and o["condition"] == "rules")
    assert ref["mean_pass_rate"] == 1.0 and ref["mean_pass_hat_k"] == 1.0 and ref["k"] == 3
    for name in ("summary.md", "summary.json", "per_task.csv", "failures.csv"):
        assert (path.parent / name).exists()


def test_api_errors_are_retried_on_resume_and_not_scored(sandbox):
    class Flaky:
        def __init__(self):
            self.fail = True

        def complete(self, sample, prompt):
            if self.fail:
                return harness.Completion("", {}, None, 0.0, None, None, error="HTTP 503: down")
            return MockClient().complete(Sample("mock/reference", sample.task, sample.condition, sample.trial), prompt)

    client = Flaky()
    samples = plan(["vendor/model"], ["T2"], ["rules"], 2)
    run(samples, client, "f", root=sandbox, log=lambda *_: None)
    cell = summarize("f", root=sandbox)["per_task"][0]
    assert cell["n"] == 0 and cell["errors"] == 2

    client.fail = False
    run(samples, client, "f", root=sandbox, log=lambda *_: None)
    cell = summarize("f", root=sandbox)["per_task"][0]
    assert cell["n"] == 2 and cell["errors"] == 0 and cell["passed"] == 2


# --------------------------------------------------------------------------- Anthropic client
from types import SimpleNamespace

from cfdi_eval.harness import AnthropicClient, RoutingClient, anthropic_cost, is_anthropic_direct, parse_anthropic


def _message(blocks, stop_reason="end_turn", **usage):
    base = {"input_tokens": 100, "output_tokens": 50, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
    return SimpleNamespace(content=blocks, stop_reason=stop_reason, model="claude-opus-5-5",
                           usage=SimpleNamespace(**(base | usage)))


class _FakeStream:
    def __init__(self, outcome):
        self._outcome = outcome

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get_final_message(self):
        if isinstance(self._outcome, BaseException):
            raise self._outcome
        return self._outcome


class _FakeMessages:
    def __init__(self, outcome):
        self.outcome, self.calls = outcome, []

    def stream(self, **params):
        self.calls.append(params)
        return _FakeStream(self.outcome)


def _anthropic_client(outcome, **kwargs):
    pytest.importorskip("anthropic")
    client = AnthropicClient("test-key", **kwargs)
    fake = _FakeMessages(outcome)
    client._client = SimpleNamespace(messages=fake)
    return client, fake


def test_routing_by_model_id():
    assert is_anthropic_direct("claude-opus-5-5")
    assert not is_anthropic_direct("anthropic/claude-opus-5-5")  # OpenRouter id
    assert not is_anthropic_direct("openai/gpt-5")
    assert not is_anthropic_direct("mock/reference")
    seen = []
    fake = lambda name: SimpleNamespace(complete=lambda s, p: seen.append((name, s.model)))
    router = RoutingClient({"anthropic": fake("anthropic"), "openrouter": fake("openrouter")})
    router.complete(Sample("claude-sonnet-5-5", "T1", "rules", 0), "x")
    router.complete(Sample("anthropic/claude-sonnet-5-5", "T1", "rules", 0), "x")
    assert seen == [("anthropic", "claude-sonnet-5-5"), ("openrouter", "anthropic/claude-sonnet-5-5")]


def test_anthropic_cost_uses_cache_rates():
    usage = {"input_tokens": 1_000_000, "output_tokens": 1_000_000, "cache_read_input_tokens": 1_000_000,
             "cache_write_5m_tokens": 1_000_000, "cache_write_1h_tokens": 1_000_000}
    # Opus 5.5: 4 input + 20 output + 0.20 cache read + 5 (1.25 x 4, 5-minute write) + 8 (2 x 4, 1-hour write)
    assert anthropic_cost("claude-opus-5-5", usage) == pytest.approx(37.20)
    assert anthropic_cost("claude-unknown-9", usage) is None


def test_parse_anthropic_keeps_only_text_and_counts_cached_prompt():
    blocks = [SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text="answer "),
              SimpleNamespace(type="text", text="```json\n{}\n```")]
    c = parse_anthropic(_message(blocks, cache_read_input_tokens=900), "claude-opus-5-5", 1.5)
    assert c.text == "answer ```json\n{}\n```"
    assert c.usage["prompt_tokens"] == 1000 and c.usage["completion_tokens"] == 50
    assert c.usage["resolved_model"] == "claude-opus-5-5"
    assert c.finish_reason == "end_turn" and c.provider == "anthropic" and c.error is None
    assert c.cost_usd == pytest.approx((100 * 4 + 50 * 20 + 900 * 0.20) / 1e6)
    # cache write breakdown from the API: 5-minute at 1.25x, 1-hour at 2x
    m = _message([], cache_creation_input_tokens=300,
                 cache_creation=SimpleNamespace(ephemeral_5m_input_tokens=100, ephemeral_1h_input_tokens=200))
    c = parse_anthropic(m, "claude-opus-5-5", 0.0)
    assert (c.usage["cache_write_5m_tokens"], c.usage["cache_write_1h_tokens"]) == (100, 200)
    assert c.cost_usd == pytest.approx((100 * 4 + 50 * 20 + 100 * 5 + 200 * 8) / 1e6)


def test_anthropic_request_sends_no_sampling_params_and_effort_only_when_set():
    client, fake = _anthropic_client(_message([SimpleNamespace(type="text", text="{}")]))
    client.complete(Sample("claude-opus-5-5", "T1", "rules", 0), "PROMPT")
    params = fake.calls[0]
    assert params["messages"] == [{"role": "user", "content": "PROMPT"}]
    assert params["cache_control"] == {"type": "ephemeral", "ttl": "1h"}
    for absent in ("temperature", "top_p", "top_k", "output_config", "fallbacks", "betas"):
        assert absent not in params
    # thinking stays adaptive (as by default); only its summary is made visible for the transcripts
    assert params["thinking"] == {"type": "adaptive", "display": "summarized"}
    client, fake = _anthropic_client(_message([]), reasoning_effort="xhigh")
    client.complete(Sample("claude-opus-5-5", "T1", "rules", 0), "PROMPT")
    assert fake.calls[0]["output_config"] == {"effort": "xhigh"}


def test_reasoning_is_kept_for_transcripts():
    blocks = [SimpleNamespace(type="thinking", thinking="Check the rate."), SimpleNamespace(type="text", text="{}")]
    assert parse_anthropic(_message(blocks), "claude-opus-5-5", 0.0).reasoning == "Check the rate."
    assert parse_anthropic(_message([SimpleNamespace(type="thinking", thinking="")]), "claude-opus-5-5", 0.0).reasoning is None
    from cfdi_eval import harness
    payload = {"choices": [{"message": {"content": "{}", "reasoning": "Step 1."}, "finish_reason": "stop"}], "usage": {}}
    assert harness._parse_openrouter(payload, 0.0).reasoning == "Step 1."
    payload["choices"][0]["message"] = {"content": "{}", "reasoning_details": [
        {"type": "reasoning.summary", "summary": "Summary."}, {"type": "reasoning.encrypted", "data": "xx"}]}
    assert harness._parse_openrouter(payload, 0.0).reasoning == "Summary."


def test_anthropic_refusal_is_graded_not_an_error():
    client, _ = _anthropic_client(_message([], stop_reason="refusal"))
    c = client.complete(Sample("claude-opus-5-5", "T1", "rules", 0), "PROMPT")
    assert c.error is None and c.text == "" and c.finish_reason == "refusal"


def test_anthropic_api_errors_become_sample_errors():
    anthropic = pytest.importorskip("anthropic")
    import httpx2
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    status = anthropic.APIStatusError("overloaded", response=httpx2.Response(529, request=request), body=None)
    cases = ((status, "HTTP 529"), (anthropic.APIConnectionError(request=request), "APIConnectionError"),
             (anthropic.AnthropicError("no credentials"), "AnthropicError"), (ValueError("bad stream"), "ValueError"))
    for exc, prefix in cases:
        client, _ = _anthropic_client(exc)
        c = client.complete(Sample("claude-opus-5-5", "T1", "rules", 0), "PROMPT")
        assert c.error.startswith(prefix)


# --------------------------------------------------------------------------- progress line and cost limit
from cfdi_eval.harness import Completion, Progress, format_duration


def test_format_duration():
    assert format_duration(0) == "00:00"
    assert format_duration(75.9) == "01:15"
    assert format_duration(3 * 3600 + 62) == "03:01:02"


def _rec(passed=True, cost=0.01, error=None):
    return {"error": error, "cost_usd": cost, "grade": None if error else {"passed": passed, "score": 1.0 if passed else 0.5}}


def test_progress_eta_cost_and_counts():
    now = [100.0]
    p = Progress(10, max_cost_usd=0.05, clock=lambda: now[0])
    assert "ETA estimating" in p.line()
    now[0] = 130.0  # 30 s for 2 samples -> 15 s each, 8 left -> 2:00
    p.add(_rec(True, 0.02))
    p.add(_rec(False, 0.02))
    assert p.line() == "elapsed 00:30 | ETA 02:00 | cost $0.0400/$0.05 | pass 1 fail 1 err 0"
    assert not p.over_budget
    p.add(_rec(error="HTTP 529", cost=None))  # API errors are not unpriced answers
    p.add(_rec(True, 0.01))
    assert p.over_budget and "err 1" in p.line() and "+?" not in p.line()
    p.add(_rec(True, None))  # graded answer with no known price
    assert "cost $0.0500+?/$0.05" in p.line()


class _PricedClient:
    def complete(self, sample, prompt):
        return Completion("not json", {}, 0.30, 0.0, "stop", "fake")


def test_cost_limit_stops_new_samples_and_resume_finishes(tmp_path):
    for sub in ("tasks", "rulebook", "reference"):
        shutil.copytree(ROOT / sub, tmp_path / sub)
    samples = plan(["fake/model"], ["T1"], ["rules"], 5)
    lines = []
    run(samples, _PricedClient(), "budget", concurrency=1, root=tmp_path, log=lines.append, max_cost_usd=0.50)
    done = load_samples(tmp_path / "results" / "raw" / "budget" / "samples.jsonl")
    # 0.30 + 0.30 crosses 0.50; with one worker nothing else has started, so exactly two samples ran
    assert len(done) == 2
    assert any(line.startswith("Cost limit $0.50 reached") for line in lines)
    run(samples, _PricedClient(), "budget", concurrency=1, root=tmp_path, log=lines.append)
    assert len(load_samples(tmp_path / "results" / "raw" / "budget" / "samples.jsonl")) == 5


def test_ctrl_c_keeps_finished_samples_and_exits_130(tmp_path):
    for sub in ("tasks", "rulebook", "reference"):
        shutil.copytree(ROOT / sub, tmp_path / sub)
    calls, lines = [0], []

    def log(line):
        calls[0] += 1
        lines.append(line)
        if calls[0] == 2:  # first progress line
            raise KeyboardInterrupt

    with pytest.raises(SystemExit) as exc:
        run(plan(["mock/reference"], ["T1"], ["rules"], 20), MockClient(), "intr", concurrency=1, root=tmp_path, log=log)
    assert exc.value.code == 130
    assert any(line.startswith("\nInterrupted after") for line in lines)
    saved = load_samples(tmp_path / "results" / "offline" / "intr" / "samples.jsonl")
    assert 1 <= len(saved) < 20


class _CrashingClient:
    def __init__(self):
        self.calls = 0

    def complete(self, sample, prompt):
        self.calls += 1
        raise RuntimeError("bug")


def test_unexpected_error_cancels_queued_samples(tmp_path):
    for sub in ("tasks", "rulebook", "reference"):
        shutil.copytree(ROOT / sub, tmp_path / sub)
    client = _CrashingClient()
    with pytest.raises(RuntimeError):
        run(plan(["fake/model"], ["T1"], ["rules"], 30), client, "crash", concurrency=1, root=tmp_path, log=lambda _: None)
    time.sleep(0.2)
    assert client.calls < 30  # queued samples were cancelled, not all sent


def test_order_for_cache_runs_one_trial_per_prompt_first():
    from cfdi_eval.harness import order_for_cache
    samples = plan(["m/a", "m/b"], ["T1", "T4"], ["rules", "norules"], 3)
    warm, rest = order_for_cache(samples)
    assert len(warm) == 8 and all(s.trial == 0 for s in warm)
    assert len(rest) == 16 and [s.trial for s in rest] == [1] * 8 + [2] * 8
    # resumed run: trial 0 of one prompt already done, so its first pending trial warms the cache
    pending = [s for s in samples if s.key != "m/a|T1|rules|0"]
    warm, _ = order_for_cache(pending)
    assert Sample("m/a", "T1", "rules", 1) in warm and len(warm) == 8


def test_progress_reports_cache_share():
    p = Progress(2)
    p.add({"error": None, "cost_usd": 0.0, "grade": {"passed": True}, "usage": {"prompt_tokens": 1000}})
    p.add({"error": None, "cost_usd": 0.0, "grade": {"passed": True},
           "usage": {"prompt_tokens": 1000, "cache_read_input_tokens": 900}})
    assert (p.prompt_tokens, p.cache_read_tokens) == (2000, 900)


def test_mock_runs_go_to_offline_dir_and_live_runs_to_raw(tmp_path):
    from cfdi_eval.harness import run_dir
    for sub in ("tasks", "rulebook", "reference"):
        shutil.copytree(ROOT / sub, tmp_path / sub)
    path = run(plan(["mock/reference"], ["T1"], ["rules"], 1), MockClient(), "chk", root=tmp_path, log=lambda _: None)
    assert path == tmp_path / "results" / "offline" / "chk" / "samples.jsonl"
    assert run_dir("chk", tmp_path) == path.parent  # summarize finds it without being told
    assert summarize("chk", root=tmp_path)["overall"]
    with pytest.raises(SystemExit):  # same id for a live run would mix the two
        run_dir("chk", tmp_path, offline=False)
    assert run_dir("new", tmp_path) == tmp_path / "results" / "raw" / "new"


def test_noisy_mock_never_corrupts_only_an_alternative():
    from cfdi_eval.harness import _corrupt
    import random
    reference = {"drafts": [{"id": "D6", "MetodoPago": "PUE", "FormaPago": "03",
                             "alternatives": [{"MetodoPago": "PPD", "FormaPago": "99"}]}]}
    for seed in range(20):
        corrupted = json.loads(_corrupt(reference, random.Random(seed)))
        assert corrupted["drafts"][0]["alternatives"] == reference["drafts"][0]["alternatives"]


def test_resume_refuses_samples_made_with_a_different_prompt(sandbox):
    samples = plan(["mock/reference"], ["T1", "T2"], ["norules"], 1)
    path = run(samples, MockClient(), "v", root=sandbox, log=lambda *_: None)
    lines_before = path.read_text()
    instruction = sandbox / "tasks" / "T2-payment-method-form" / "instruction.txt"
    instruction.write_text(instruction.read_text() + "\nChanged.\n")
    with pytest.raises(ValueError, match="T2 norules"):
        run(plan(["mock/reference"], ["T1", "T2"], ["norules"], 2), MockClient(), "v", root=sandbox, log=lambda *_: None)
    assert path.read_text() == lines_before  # nothing written, prompts folder untouched
    assert "Changed." not in (path.parent / "prompts" / "T2.norules.txt").read_text()


def test_resume_refuses_other_generation_settings(sandbox):
    samples = plan(["mock/reference"], ["T1"], ["norules"], 1)
    high = {"max_tokens": 32000, "reasoning_effort": "high"}
    path = run(samples, MockClient(), "s", root=sandbox, log=lambda *_: None, settings=high)
    assert json.loads(path.read_text().splitlines()[0])["settings"] == high
    lines_before = path.read_text()
    more = plan(["mock/reference"], ["T1"], ["norules"], 2)
    with pytest.raises(ValueError, match="other settings"):
        check_resumable(more, "s", root=sandbox, settings={"max_tokens": 32000, "reasoning_effort": "low"})
    with pytest.raises(ValueError, match="other settings"):
        run(more, MockClient(), "s", root=sandbox, log=lambda *_: None, settings={"max_tokens": 16000, "reasoning_effort": "high"})
    assert path.read_text() == lines_before
    run(more, MockClient(), "s", root=sandbox, log=lambda *_: None, settings=high)  # same settings resume fine


def test_git_state_is_recorded():
    from run_eval import git_state
    state = git_state()
    assert set(state) == {"git_commit", "git_dirty"}
    assert state["git_commit"] is None or len(state["git_commit"]) == 40


def test_cli_refuses_changed_prompts_without_writing_settings(sandbox, monkeypatch, capsys):
    import run_eval
    from cfdi_eval import harness as h
    monkeypatch.setattr(h, "ROOT", sandbox)
    run(plan(["mock/reference"], ["T1"], ["norules"], 1), MockClient(), "cli", root=sandbox, log=lambda *_: None)
    instruction = sandbox / "tasks" / "T1-receptor-identity" / "instruction.txt"
    instruction.write_text(instruction.read_text() + "\nChanged.\n")
    monkeypatch.setattr(run_eval, "check_resumable", lambda samples, run_id, settings=None: h.check_resumable(samples, run_id, sandbox, settings))
    monkeypatch.setattr(run_eval, "_write_run_config", lambda args: pytest.fail("settings written"))
    code = run_eval.main(["run", "--models", "mock/reference", "--tasks", "T1", "--conditions", "norules",
                          "--trials", "1", "--run-id", "cli"])
    assert code == 2 and "different prompt for T1 norules" in capsys.readouterr().err



def test_cost_limit_overshoot_is_bounded_by_concurrency(tmp_path):
    for sub in ("tasks", "rulebook", "reference"):
        shutil.copytree(ROOT / sub, tmp_path / sub)
    samples = plan(["fake/model"], ["T1", "T2", "T3"], ["rules"], 10)
    run(samples, _PricedClient(), "bound", concurrency=3, root=tmp_path, log=lambda _: None, max_cost_usd=0.50)
    done = load_samples(tmp_path / "results" / "raw" / "bound" / "samples.jsonl")
    # The limit is crossed by the second finished sample; at most the other two workers' samples were running.
    assert 2 <= len(done) <= 4


def test_summary_reports_each_tier(sandbox):
    samples = plan(["mock/reference"], ["T1", "T2", "T8", "T10"], ["norules"], 1)
    path = run(samples, MockClient(), "tiers", root=sandbox, log=lambda *_: None)
    summary = summarize("tiers", root=sandbox)
    tiers = {(t["tier"], t["tasks"], t["mean_pass_rate"]) for t in summary["by_tier"]}
    assert tiers == {("baseline", 2, 1.0), ("frontier", 2, 1.0)}
    assert {c["task"]: c["tier"] for c in summary["per_task"]} == {"T1": "baseline", "T2": "baseline",
                                                                  "T8": "frontier", "T10": "frontier"}
    assert "## By tier" in (path.parent / "summary.md").read_text()


def test_report_writes_transcripts_charts_and_selection(sandbox):
    from cfdi_eval.report import select_transcripts
    samples = plan(["mock/noisy"], ["T1", "T8"], ["norules"], 3)
    path = run(samples, MockClient(), "rep", root=sandbox, log=lambda *_: None)
    summarize("rep", root=sandbox)  # the CLI does this after every run, resumed or not
    out = path.parent
    assert (out / "pass_rate.svg").read_text().startswith("<svg") and (out / "per_task.svg").exists()
    files = sorted(p.name for p in (out / "transcripts" / "mock_noisy").iterdir())
    assert files == [f"{t}.norules.t{i}.md" for t in ("T1", "T8") for i in range(3)]
    text = (out / "transcripts" / "mock_noisy" / "T1.norules.t0.md").read_text()
    assert "Mock reasoning summary for T1." in text and "## Response (verbatim)" in text
    assert "![Pass rate" in (out / "summary.md").read_text()
    picked = select_transcripts("rep", sandbox)
    index = (picked / "README.md").read_text()
    assert index.count("| mock/noisy | norules |") == 2
    copied = next((picked / "mock_noisy").iterdir()).read_text()
    assert "results/offline/rep/prompts/" in copied  # prompt link points back to the run folder
