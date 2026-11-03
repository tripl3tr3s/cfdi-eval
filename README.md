# CFDI 4.0 Rule-Application Eval

Status: work in progress for the micro1 Eval Hackathon (submission deadline 2026-11-08, 23:15 Mexico City). Tasks, reference solutions, graders and the model harness are built; model runs and results are next.

## What it tests
Whether frontier models know Mexican e-invoicing (CFDI 4.0, Complemento de Pagos 2.0) and cash-basis IVA rules well enough to apply them precisely across several related documents, the way an accountant uses them today: a general-purpose model, asked directly, with no rules in its context.

Two conditions, the same tasks and inputs:
- **Main score (`norules`):** the model gets the task and its input files only. Accountants who generate invoices or manage accounts with a chat model expect this knowledge to come from training; they rarely have the time or skills to add rulebooks to every conversation, and the author knows of no tool except their own DISAI_Conta platform that puts such rules into a model's context.
- **Upper bound (`rules`):** the same task with a rulebook of the relevant rules in the prompt (`rulebook/`). The gap between the two conditions shows how much of each model's error is missing knowledge rather than reasoning. In the pilot runs every Claude model passed every task with the rulebook, so giving the rules closes the gap (`results/pilots/`).

## Layout
| Path | Contents |
|---|---|
| `rulebook/` | The rules given to the model in the upper-bound condition, with sources and their verification status |
| `tasks/<task>/README.md` | Author spec: scenario, expected answer, why it is hard, evidence, grading |
| `tasks/<task>/instruction.txt` | What the model is asked, including the answer format and what is graded |
| `tasks/<task>/input/` | Synthetic CFDI XMLs, CSF excerpts, bank statement, SAT status, as the model sees them |
| `reference/<task>.json` | Reference answers, in the exact shape the model must return |
| `cfdi_eval/` | Scenario data, input generator, reference solver, prompt builder |
| `graders/` | One deterministic code grader per task (no LLM judge) |
| `tests/` | Grader validation: references pass, wrong answers fail, tolerated variants pass |
| `results/raw/<run_id>/` | The submission's model runs: samples, summaries, prompts, run settings (to come) |
| `results/offline/<run_id>/` | Offline pipeline checks with mock models, no API calls. Not model results |
| `results/pilots/` | Exploratory runs (cost, caching, harness and task checks), several on earlier task versions, each with its commit. Not the submission's results |
| `transcripts/` | Representative transcripts (to come) |

## Tasks
| ID | Task | Graded fields | Pass condition |
|---|---|---|---|
| T1 | Receiver identity from messy client data | 15 | all |
| T2 | Payment method and form for nine draft invoices | 18 | all |
| T3 | Chain of partial payments across two invoices | 22 | all |
| T4 | Taxes inside a payment that covers two invoices | 18 | all |
| T5 | USD invoice paid in MXN | 18 | all |
| T6 | Related CFDIs for seven business situations | 71 | all |
| T7 | Capstone: one month's IVA on a cash basis | 17 | the five totals |

Each grader also returns a partial-credit score (correct fields / graded fields).

## How the reference answers and graders are checked
- `cfdi_eval/scenarios.py` holds every number once. The generator renders it into the model's inputs; the solver applies the rulebook to it.
- `tests/test_solver.py` compares the solver with values typed by hand from the task specs.
- `tests/test_graders.py` runs every grader on: the reference (must pass with score 1.0); 45 wrong answers, at least three per task, most of them failures seen while building DISAI_Conta and sat-mcp (each must fail on the targeted field); 21 variants that SAT's own rules accept, such as truncated instead of rounded totals, a tax amount at the edge of SAT's tolerance, an optional total left out, or a different procedure SAT allows (each must pass); unparsable and wrongly shaped answers; and regressions found in code review (NaN amounts, extra tax lines, unrelated JSON after the answer).
- Where the law allows more than one valid answer (the same-month option is voluntary, optional payment totals, two SAT procedures for advances), graders accept each of them in both conditions, so the main score never depends on guessing one of the eval's choices.
- `tests/test_inputs.py` checks that the committed inputs and references are current, that the prompts do not contain answer values, that every synthetic CFDI's totals add up, and that the rulebook's author notes never reach the model.

## How to run
Python 3.10+. OpenRouter and mock runs use the standard library only; Anthropic API runs need the `anthropic` SDK (pinned in `requirements.txt`). Tests need pytest.

Two providers, chosen by the model id:
- An id with a slash (`openai/gpt-5`, `anthropic/claude-opus-5-5`) goes to OpenRouter (`OPENROUTER_API_KEY`).
- A bare Claude id (`claude-opus-5-5`, `claude-sonnet-5-5`) goes to the Anthropic API directly (`ANTHROPIC_API_KEY`, or an `ant auth login` profile). This gives the exact model version Anthropic served (`usage.resolved_model` in each sample) and caches the prompt across trials (1-hour cache). Caching does not change outputs. The harness runs one trial of every prompt first, which writes the caches, then the remaining trials, so trials after the first can read them. At the end of a run it prints the share of prompt tokens read from cache, so the saving can be checked.

One run can mix both. Only the key for the providers you use is needed.

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env                    # then set OPENROUTER_API_KEY
.venv/bin/python -m pytest -q           # grader validation suite
.venv/bin/python run_eval.py run --models mock/noisy --trials 3 --run-id offline-check   # no key needed
.venv/bin/python run_eval.py run --models <openrouter-id>,<openrouter-id> --trials 5 --max-tokens 32000 --run-id full-1
.venv/bin/python run_eval.py run --models claude-opus-5-5,claude-sonnet-5-5,claude-haiku-5-5 --reasoning-effort high --trials 5 --max-tokens 32000 --run-id claude-1
```

Other commands: `run_eval.py models <filter>` lists OpenRouter ids and prices; `run_eval.py prompt T4 [--no-rules]` prints the exact prompt; `run_eval.py summarize --run-id full-1` regrades a run with the current graders. `python -m cfdi_eval.build` regenerates inputs and references from `cfdi_eval/scenarios.py`.

Harness behavior:
- No temperature or other sampling parameter is sent; every model runs at its provider default. `--reasoning-effort` is optional and off by default.
- Default effort differs between Claude models (medium on Opus 5.5 and Haiku 5.5, high on Sonnet 5.5), so at defaults the larger model can think less than the smaller one. Reported Claude runs pass the same `--reasoning-effort` to every model; the harness prints a note when it is omitted. `xhigh` and `max` are Anthropic-only.
- Anthropic server-side refusal fallbacks are not enabled: they would let a different model answer and credit it to the requested one. A refusal is recorded as `finish_reason: refusal` and graded (it fails).
- Anthropic cost is computed from token usage and the list prices in `cfdi_eval/harness.py` (`ANTHROPIC_PRICES`, as of 2026-10-06); OpenRouter cost is the amount OpenRouter reports.
- Progress: one line per graded sample, for example `[12/140] claude-opus-5-5 T3 rules t2: fail 0.82 | elapsed 03:12 | ETA 34:10 | cost $0.4210/$5.00 | pass 7 fail 4 err 1`. Cost and counts cover this invocation only; `+?` after the cost means some samples had no known price. The plain format is deliberate: it reads the same in a terminal, a CI log or a file.
- `--max-cost USD` stops starting new samples once this invocation has spent that much; samples already running still finish, so spend can exceed it by up to `--concurrency` samples. Ctrl-C stops the same way. In both cases rerunning the same command resumes.
- Runs with mock models are written to `results/offline/<run_id>/`, never to `results/raw/`, so an offline check cannot be mistaken for model results. `summarize` finds a run in either folder, and one run id cannot be used in both.
- Each invocation appends its settings (models, providers, effort, max tokens, SDK and Python versions, git commit and whether the working tree had uncommitted changes outside `results/`) to `run_config.jsonl` in the run folder.
- A rerun with the same `--run-id` refuses to start if any task's prompt differs from the one its stored samples were made with, so one run never mixes task versions. Live runs are written to `results/raw/`; pilots are moved to `results/pilots/` by hand afterwards.
- Each sample is graded as it arrives and appended to `results/raw/<run_id>/samples.jsonl` with the full response, token usage, OpenRouter's reported cost and latency. A rerun with the same `--run-id` skips graded samples and retries API errors, which are never scored as model failures.
- Conditions: `norules` (the main score) gives the task and inputs only; `rules` (the upper bound) adds the rulebook. Both run by default. Instructions say "apply the rules" without citing rule IDs, so they read the same in both conditions.
- Outputs per run: `summary.md` and `summary.json` (pass rate with a task-resampling bootstrap interval, unbiased pass@k and pass^k, mean partial score, cost), `per_task.csv` (Wilson intervals per task), `failures.csv` (every failed sample with its wrong fields), and the exact prompts sent.

## Offline check (included)
`results/offline/mock-demo/` is an end-to-end check of the harness with no API calls: `mock/reference` answers every task with the reference (must score 100%), and `mock/noisy` corrupts one value in about 40% of answers (must lose points on exactly those). It shows the harness, graders and summary work together. It says nothing about any real model. Reproduce it with:

```bash
.venv/bin/python run_eval.py run --models mock/reference,mock/noisy --trials 5 --conditions rules,norules --run-id mock-demo
```

## Provenance
To be completed before submission. Existed before the hackathon: the author's ai-reliability-eval-lab (methods reused: reference and counterexample grader tests, pass^k, Wilson intervals), the sat-mcp server (used only to cross-check reference answers), and production experience with DISAI_Conta (used to choose the failure modes). Built during the hackathon: everything in this repository.

## AI use
To be completed before submission.
