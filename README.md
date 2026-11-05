# CFDI 4.0 Rule-Application Eval

Can a frontier model, asked directly with no rules in its context, apply current Mexican e-invoicing and payroll rules precisely enough that an accountant could file its answer? Five expert-built tasks (T8-T12) say: not yet. Models get almost every field right and still fail, on rules that changed recently and on documents that look wrong but are valid.

Without the rules, the best model (GPT-6.1 Sol) passes 80% of the tasks and the others 0% to 53%, while the closed models get 92% to 99% of the graded fields right (DeepSeek V4 Pro, open weights, 81%). 11 of the 36 failed trials of the closed models hinge on a single document, request or employee. With the rules in the prompt, 24 of 25 trials pass, and the one failure is arithmetic. The gap closes when the current rules are in front of the model: what the models lack is the rules, not the ability to apply them once stated.

## Results (run `final-1`)

| Model (settings) | Trials per task | Pass rate (95% CI) | pass^3 | Mean field score | With the rulebook (1 trial) | Cost per full run |
|---|---|---|---|---|---|---|
| GPT-6.1 Sol (`openai/gpt-6.1-sol`) | 3 | 80% (40% to 100%) | 80% | 99% | 100% (5 of 5) | $0.34 |
| Claude Opus 5.5 (`claude-opus-5-5`) | 3 | 53% (20% to 80%) | 20% | 96% | 100% (5 of 5) | $1.28 |
| Grok 4.7 (`x-ai/grok-4.7`) | 3 | 20% (0% to 60%) | 20% | 95% | 100% (5 of 5) | $1.72 |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`) | 3 | 7% (0% to 20%) | 0% | 92% | 80% (4 of 5) | $0.56 |
| DeepSeek V4 Pro 0813 (`deepseek/deepseek-v4-pro-0813`), 128k limit | 3 | 0% (0% to 0%) | 0% | 81% | 100% (5 of 5) | $0.48 |

All models: reasoning effort `high`, output limit 32,000 tokens (DeepSeek: 128,000, see below), provider default sampling. Tasks T8-T12; the interval resamples tasks. Cost per full run is one trial of the five tasks without the rulebook.

**DeepSeek's token limit.** At 32,000 tokens DeepSeek spent the whole limit reasoning in all 15 trials and never wrote an answer (run `final-1`, $0.98). A one-try probe showed it needs a little more (33,305 tokens on T10), so it was rerun with 128,000 tokens in [`results/raw/final-1-deepseek-128k/`](results/raw/final-1-deepseek-128k/summary.md); the row above is that run. Its answers used 23,571 to 81,177 output tokens, so a 32,000 limit would have cut off most of them. Every other model finished within 32,000 tokens, except Grok, whose provider does not enforce the limit (see Harness behavior).

![Pass rate per model with 95% interval](results/raw/final-1/pass_rate.svg)

![Trials passed per model and task](results/raw/final-1/per_task.svg)

How to read it:
- **Pass** means every graded field of the task is right. A CFDI with one wrong field is rejected, cancelled or corrected, so a near miss is a fail.
- **Mean field score** is the share of graded fields that were right. It shows how close each model came.
- **pass^3** is the chance that three tries in a row all pass, the consistency an accountant needs.
- **With the rulebook** is the same task with the relevant rules in the prompt, one trial per task. It shows whether a failure goes away once the rule is stated (missing knowledge) or persists (faulty application). The rulebook ([`rulebook/README.md`](rulebook/README.md), about 3,500 words) states general rules as SAT and the laws word them and names no task, case or answer, but it is scoped to the rules these tasks test and includes their exceptions and the 2026 figures. A pass with it shows the model can apply a stated rule, not that it would find that rule in the full RMF.
- Intervals are wide: five tasks and three trials per model. They are reported so the spread is visible, not hidden.

Full summary, charts and every transcript: [`results/raw/final-1/summary.md`](results/raw/final-1/summary.md). Representative transcripts, at least one failure per task per model: [`transcripts/final-1/`](transcripts/final-1/).

## Why it matters
Every sale, payment, cancellation and payroll in Mexico is documented as a CFDI, an XML stamped by SAT. Accountants, small-business owners and payroll clerks increasingly ask a general-purpose chat model how to fill one in. A wrong field costs real money:
- a customer whose invoice or payment CFDI is wrong cannot deduct the expense or credit the IVA;
- a cancellation filed with the wrong motivo, or without the receiver's acceptance when it is required, does not go through, and the income stays declared;
- an employer that under-withholds payroll ISR is jointly liable for the tax (CFF art. 26, fracción I).

These are not rare edge cases. They are the rules an accounting firm applies every month, and several changed between 2024 and 2026 (cancellation deadlines, global invoices, the payroll subsidy), after or close to most models' training data.

## The tasks
| ID | Task | Graded fields | What makes it hard |
|---|---|---|---|
| T8 | Audit 22 issued CFDIs (XMLs, customer data, bank statement, SAT status): list every wrong field with its correct value, and whether each payment CFDI was issued late | 43 | 8 of the 22 are correct but built to look wrong (same-month PUE, accents copied from the CSF, a payment CFDI issued on the last allowed day); over-correcting fails as surely as missing an error |
| T9 | One USD payment over invoices in MXN, USD and EUR, with an exempt line, a 0% line and IVA and ISR withholdings: the whole Pago node and Totales | 90 | Three-way EquivalenciaDR, proportional tax bases to six decimals, one RetencionP per tax, Totales in MXN |
| T10 | Thirteen cancellation requests: can it still be cancelled, is the receiver's acceptance required, motivo, what must be issued or cancelled first | 78 | Rules changed in 2022 and 2025; competing exceptions (the 1,000.00 threshold does not cover payment CFDIs; a holiday moves the deadline; fuel with Carta Porte needs explicit acceptance) |
| T11 | Global CFDIs for sales to the general public, and nominative invoices requested for tickets already in a global | 111 | RESICO versus the former RIF, Meses codes for bimonthly periods, the form of payment of the largest ticket, two legal procedures for a nominative request but only one for fuel |
| T12 | December 2026 payroll ISR for six employees | 87 | The employment-subsidy decree of DOF 31-12-2025 (15.02% of the UMA, $11,492.66 limit), exemptions measured in UMA, the subsidy reduces ISR but is never paid in cash |

Each task folder (`tasks/<task>/`) holds the author's spec with every expected value and its legal source (`README.md`), the instruction the model receives (`instruction.txt`), and the inputs (`input/`). All companies, people, RFCs and UUIDs are synthetic.

**Development tier (T1-T7).** The eval started with seven simpler tasks of one or two rules each (receiver identity, payment method and form, partial payments, taxes inside a payment, a USD invoice paid in MXN, related CFDIs, monthly cash-basis IVA). In a one-trial screen (`results/pilots/frontier-pilot-1`) Opus 5.5, GPT-6.1 Sol and Grok 4.7 passed all seven; Gemini 4 Argon passed six (one answer cut off at the token limit) and DeepSeek V4 Pro passed four. They separate smaller models from frontier ones but not frontier models from each other, so T8-T12 were built to do that. T1-T7 stay in the repository with their graders and tests; they are not part of the reported score.

## How the graders are checked
The graders are plain code, one per task, with no LLM judge (`graders/`). They are the part of this eval the author trusts most, and they were tested before any model saw a task:
- **The reference passes.** Every task's reference answer (`reference/<task>.json`) scores 100%. The references come from a solver (`cfdi_eval/solver.py`) that applies the rulebook to the scenario data, and the solver is checked against values typed by hand from the specs (`tests/test_solver.py`).
- **Wrong answers fail.** 42 deliberately wrong answers for T8-T12 (87 across all twelve tasks), most of them mistakes seen in production while building DISAI_Conta and sat-mcp or outdated versions of rules that changed. Each must fail on the field it targets.
- **Every legal answer passes.** 26 variants for T8-T12 (47 in all) that SAT's own rules accept: truncated instead of rounded totals, an amount at the edge of SAT's cross-currency tolerance, either of two legal procedures for a nominative request, the optional RLISR art. 174 method for the aguinaldo, the subsidy computed from the decree's operative text or from its preamble. Each must pass. Where the law allows more than one answer, the grader accepts all of them, so no model fails for not guessing the author's choice.
- **Malformed answers fail cleanly:** unparsable JSON, wrong shapes, NaN amounts, extra tax lines, unrelated JSON after the answer.
- **The inputs are checked:** the prompts contain no answer values, every synthetic CFDI's totals add up, the no-rulebook prompt does not give away the facts a task tests (such as the 2026 subsidy figures), and each T8 CFDI differs from its correct version exactly at the fields the reference lists (`tests/test_inputs.py`).

313 tests in all: `.venv/bin/python -m pytest -q`.

One false fail was found this way and fixed. In an early pilot Haiku answered PPD with FormaPago 99 for a cheque due in the month of issue; the grader expected PUE, but the same-month option is voluntary (RMF 2.7.1.39), so both are legal. Since then every grader accepts every legally valid answer, and every model failure in the reported runs was checked against the primary source before being counted as a model error (see the task notes below).

## What the models got wrong
<!-- DRAFT from the verified failures; the author rewrites in their own words. -->
Trials passed without the rulebook, out of 3, in the order Sol / Opus / Grok / Sonnet / DeepSeek. Transcripts are in [`results/raw/final-1/transcripts/`](results/raw/final-1/transcripts/index.md).

- **T8, CFDI audit (0 / 2 / 0 / 0 / 0).** The trap that caught the most models is a valid document. F03 is paid by cheque in the month of issue and filed as PUE, which RMF 2.7.1.39 allows. Grok and Sonnet "corrected" it in all three trials, DeepSeek in two, Opus in one ([Opus t1](results/raw/final-1/transcripts/claude-opus-5-5/T8.norules.t1.md)). Sol's only failure in the whole run is here, the same in all three trials: it accepted a TasaOCuota of `0.16` that the catalog requires as `0.160000` ([Sol t0](results/raw/final-1/transcripts/openai_gpt-6.1-sol/T8.norules.t0.md)). Sonnet also missed planted errors (a missing EquivalenciaDR, a payment CFDI issued late), and Grok flagged EquivalenciaDR and TipoCambioP on payment CFDIs that were correct.
- **T9, multi-currency payment (3 / 1 / 3 / 1 / 0).** DeepSeek inverted the EquivalenciaDR in all three trials (0.0549 for the MXN invoice instead of 18.2), the trap T9 was built for. Every other model made the legal choices right; their failures are arithmetic at the fourth to sixth decimal: Opus computed a correct BaseDR of 261.715774 for the 0% line, then divided it by the EquivalenciaDR and wrote 301.980124 instead of 301.979739 ([Opus t0](results/raw/final-1/transcripts/claude-opus-5-5/T9.norules.t0.md)).
- **T10, cancellations (3 / 2 / 0 / 0 / 0).** The near miss: Grok's second trial got 77 of 78 fields right ([Grok t1](results/raw/final-1/transcripts/x-ai_grok-4.7/T10.norules.t1.md)). The field it missed is the shared trap. The 1,000.00 threshold that waives the receiver's acceptance does not cover payment CFDIs (RMF 2.7.1.35). Grok and Sonnet missed it in all three trials, Opus in one. R12, a diesel shipment with Carta Porte, needs the receiver's explicit acceptance (RMF 2.7.1.34). Opus and Grok answered that it can no longer be cancelled at all, from a next-day limit that does not exist. Opus wrote that it "could not confirm the exact rule text" ([Opus t2](results/raw/final-1/transcripts/claude-opus-5-5/T10.norules.t2.md)). Sonnet applied the pre-2022 three-day window and invented an explicit-acceptance rule for prior-year CFDIs.
- **T11, global invoices (3 / 0 / 0 / 0 / 0).** The form of payment of a global CFDI is that of the largest single ticket (Guía de llenado del CFDI global). Opus, Grok, Sonnet and DeepSeek missed it in every trial. All three also got the nominative-invoice procedures (S5, S6) wrong: they issued before cancelling, or used a substitution where only a credit note is allowed for fuel. Opus also split the former-RIF sales into two concepts.
- **T12, payroll ISR (3 / 3 / 0 / 0 / 0).** Stale knowledge. Grok applied a subsidy limit older than the DOF 31-12-2025 decree, so two employees got no subsidy. Sonnet used an older subsidy amount (555.97 instead of 535.65), paid the unused subsidy in cash (no longer allowed), and in one trial taxed half the overtime of a minimum-wage worker, which LISR 93-I exempts in full.
- **DeepSeek** also wrote 00000 or N/A as the global invoice's receiver postal code (it must be the issuer's LugarExpedicion) and, on T12, got the subsidy wrong in every trial.
- **With the rulebook**, every one of these traps was solved, by every model including DeepSeek. The single failure was Sonnet's T9, where one withheld amount was 1976.694979, one millionth below SAT's accepted range.

## Main failure mode and hot take
<!-- AUTHOR: to be written in your own words. Patterns confirmed by final-1 (runs a and b):
- The gap closes once the rules are stated: 24 of 75 trials pass without the rules, 24 of 25 with them (DeepSeek 0 of 15 and 5 of 5); the one rules failure is arithmetic. Caveat for the wording: the rulebook is general rules but scoped to what the tasks test (exceptions and 2026 figures included), so this shows the models can apply stated rules, not that they could find them in the full RMF.
- Shared blind spots across vendors: T11 FormaPago (Opus, Grok, Sonnet, DeepSeek, 3 of 3 each), T8 F03 same-month PUE (Grok, Sonnet 3 of 3, Opus 1), T10 R2 payment CFDI (Grok, Sonnet 3 of 3, Opus 1).
- Over-correction: the most-failed T8 item is a valid document.
- Errors are beliefs, not noise: Sol fails the same field in all three T8 trials; Opus passes 4 of 5 tasks at least once but all three trials of only 1 (pass@3 80%, pass^3 20%).
- Stale knowledge: the 2026 subsidy decree (Grok, Sonnet), the pre-2022 cancellation window (Sonnet).
- More spending did not buy correctness: Grok cost 5x Sol per run and took a median of 12 minutes per answer, for a quarter of its pass rate.
- Models sometimes flag their own guesses ("could not confirm the exact rule text") and answer anyway. -->


## Layout
| Path | Contents |
|---|---|
| `tasks/<task>/` | Author spec (`README.md`), the model's instruction (`instruction.txt`), synthetic inputs (`input/`) |
| `reference/<task>.json` | Reference answers, in the exact shape the model must return |
| `graders/` | One deterministic grader per task (`tasks.py` for T1-T7 and T9, `frontier.py` for T8 and T10-T12) |
| `rulebook/` | The rules given to the model in the upper-bound condition, each with its source and verification status |
| `cfdi_eval/` | Scenario data (`scenarios.py`), input generators (`render.py`, `render_frontier.py`), reference solver, prompt builder, harness, statistics, report |
| `tests/` | The grader and input checks described above |
| `results/raw/final-1/` | The reported run: every sample with the full response and reasoning, summary, charts, one transcript per trial, the exact prompts, run settings |
| `results/raw/final-1-deepseek-128k/` | DeepSeek V4 Pro rerun with a 128,000-token limit, same layout |
| `results/pilots/` | Exploratory runs, each with its commit; not the reported results |
| `results/offline/mock-demo/` | End-to-end check of the harness with mock models, no API calls |
| `transcripts/final-1/`, `transcripts/final-1-deepseek-128k/` | Representative transcripts: for each model, condition and task, the first failing trial, or the first trial if all passed |

## How to run
Python 3.10+. OpenRouter and mock runs use the standard library only; Anthropic API runs need the `anthropic` SDK (pinned in `requirements.txt`). Tests need pytest.

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env                   # set OPENROUTER_API_KEY, and ANTHROPIC_API_KEY for claude-* ids
.venv/bin/python -m pytest -q          # grader and input checks, no key needed
.venv/bin/python run_eval.py run --models mock/reference,mock/noisy --trials 3 --run-id offline-check   # no key needed
```

The reported run, `final-1`, was made with these commands, one after the other:

```bash
# main score: no rulebook, 3 trials
.venv/bin/python run_eval.py run --models claude-opus-5-5,claude-sonnet-5-5,openai/gpt-6.1-sol,x-ai/grok-4.7 --tasks T8,T9,T10,T11,T12 --conditions norules --trials 3 --reasoning-effort high --max-tokens 32000 --concurrency 6 --max-cost 16 --run-id final-1
# upper bound: with the rulebook, 1 trial
.venv/bin/python run_eval.py run --models claude-opus-5-5,claude-sonnet-5-5,openai/gpt-6.1-sol,x-ai/grok-4.7 --tasks T8,T9,T10,T11,T12 --conditions rules --trials 1 --reasoning-effort high --max-tokens 32000 --concurrency 6 --max-cost 7 --run-id final-1
# open-weight model, same settings (every trial was cut off at the token limit)
.venv/bin/python run_eval.py run --models deepseek/deepseek-v4-pro-0813 --tasks T8,T9,T10,T11,T12 --conditions norules --trials 3 --reasoning-effort high --max-tokens 32000 --max-cost 7.56 --run-id final-1
# open-weight model rerun with a 128,000-token limit, in its own run (a run id never mixes settings)
.venv/bin/python run_eval.py run --models deepseek/deepseek-v4-pro-0813 --tasks T8,T9,T10,T11,T12 --conditions norules --trials 3 --reasoning-effort high --max-tokens 128000 --max-cost 5 --run-id final-1-deepseek-128k
.venv/bin/python run_eval.py run --models deepseek/deepseek-v4-pro-0813 --tasks T8,T9,T10,T11,T12 --conditions rules --trials 1 --reasoning-effort high --max-tokens 128000 --max-cost 1.5 --run-id final-1-deepseek-128k
```

Other commands: `run_eval.py summarize --run-id final-1` regrades the stored samples with the current graders and rewrites the summary, charts and transcripts without any API call; `run_eval.py transcripts --run-id final-1` copies the representative transcripts; `run_eval.py prompt T10 [--no-rules]` prints the exact prompt; `run_eval.py models <filter>` lists OpenRouter ids and prices; `python -m cfdi_eval.build` regenerates inputs and references from `cfdi_eval/scenarios.py`.

### Cost and runtime
| Model | Cost per full run, no rulebook | Cost per full run, rulebook | Median time per answer, no rulebook |
|---|---|---|---|
| GPT-6.1 Sol | $0.34 | $0.29 | 1.9 min |
| Claude Opus 5.5 | $1.28 | $1.15 | 1.5 min |
| Grok 4.7 | $1.72 | $1.01 | 12.3 min (up to 25) |
| Claude Sonnet 5.5 | $0.56 | $0.58 | 1.1 min |
| DeepSeek V4 Pro 0813 (128k limit) | $0.48 | $0.35 | 7.5 min |

`final-1` cost $15.71 in all: $11.70 for the main score (60 trials, 63 minutes at concurrency 6), $3.03 for the rulebook condition (20 trials, 10 minutes) and $0.98 for DeepSeek at 32,000 tokens (15 trials, 21 minutes, all cut off). The DeepSeek rerun, `final-1-deepseek-128k`, cost $1.79 (20 trials, 38 minutes) after a $0.07 probe, so the reported results cost $17.57 in all. Anthropic cost uses prompt caching across trials. Opus, Sol, Grok and DeepSeek were cheaper with the rulebook even though the prompt is longer: with the rules in hand they reason less (Grok 41% cheaper, its median answer time halved). Sonnet cost about the same.

### Harness behavior
- **Providers.** An id with a slash (`openai/gpt-6.1-sol`) goes to OpenRouter; a bare Claude id (`claude-opus-5-5`) goes to the Anthropic API, which reports the exact model version served and caches the prompt across trials (caching does not change outputs). One run can mix both.
- **Open-weight models are pinned to one host.** OpenRouter sends open-weight models to third-party hosts, some of which serve quantized (fp4 or fp8) copies that can score differently. Each open-weight model goes only to its developer's own API (`OPENROUTER_HOSTS` in `cfdi_eval/harness.py`; DeepSeek V4 Pro 0813 to DeepSeek), with fallbacks off. If that host is down the request fails and is retried on the next run; it is never scored. Every sample records the host that answered (`provider`), and `run_config.jsonl` records the pins.
- **Settings.** No temperature or other sampling parameter is sent; every model runs at its provider default. Every reported model runs at reasoning effort `high` with a 32,000-token output limit. Grok 4.7 on OpenRouter does not enforce that limit on its reasoning (it used up to 79,000 tokens in a pilot and still finished), which is recorded per sample.
- **Refusals.** Anthropic's server-side refusal fallbacks are off, so another model never answers in place of the one requested. A refusal is graded and fails.
- **Cost.** Anthropic cost is computed from token usage and the list prices in `cfdi_eval/harness.py` (as of 2026-10-06); OpenRouter cost is the amount OpenRouter reports.
- **Budget and resuming.** `--max-cost USD` stops starting new samples once an invocation has spent that much. Rerunning the same command resumes: graded samples are skipped, and API errors are retried, never scored as model failures.
- **One configuration per run.** A rerun with the same `--run-id` refuses to start if any task's prompt, `--max-tokens` or `--reasoning-effort` differs from the stored samples. Each invocation appends its settings, git commit and whether the working tree was clean to `run_config.jsonl`.
- **What is recorded.** Each sample is graded as it arrives and stored with the full response, the reasoning the provider returns (a summary for Claude, which never returns its raw reasoning), token usage, the model version served, the host, cost and latency.
- **Outputs.** `summary.md` and `summary.json` (pass rate with a task-resampling bootstrap interval, unbiased pass@k and pass^k, mean field score, cost per full run), `pass_rate.svg` and `per_task.svg`, `per_task.csv` (Wilson intervals), `failures.csv` (every failed sample with its wrong fields), one transcript per trial, and the prompts sent.
- **Offline runs.** Mock models write to `results/offline/`, never to `results/raw/`, so a mock run cannot be mistaken for model results. `results/offline/mock-demo/` shows `mock/reference` scoring 100% on every task and `mock/noisy` losing points exactly where it corrupted a value.

## Limitations
- Five tasks and three trials per model: the intervals are wide, and the ranking between close models is not settled. The rulebook condition has one trial per task, so it shows whether the rules fix a failure, not how reliably.
- T11 grades the steps of S5 and S6 in the order SAT's Esquema de cancelación and the Guía global list them. No trial failed on the order alone.
- T12's subsidy: the decree's operative text gives 535.65 (15.02% of the 2026 monthly UMA); its preamble says 536.22. The grader accepts both.
- Grok 4.7's output limit was not enforced by its provider (see Harness behavior), so its cost per run is not bounded by the setting.
- The rulebook condition is an upper bound, not a retrieval test: the rulebook states general rules but only the ones these tasks need, with their exceptions and the 2026 figures already computed (such as the 535.65 subsidy). A model given the whole RMF and LISR would face a harder search.
- DeepSeek V4 Pro runs with a 128,000-token limit, the others with 32,000. At 32,000 it never wrote an answer, so the shared limit would have measured the limit, not the model. Its answers used up to 81,177 tokens; Grok also exceeded 32,000 because its provider ignores the limit.
- The tasks are synthetic. They reproduce situations from the author's practice and from production failures, not real taxpayers' documents.

## Provenance
- **Existed before the hackathon:** the author's ai-reliability-eval-lab (methods reused here: reference and counterexample grader tests, pass^k, Wilson intervals); the sat-mcp server, used only to cross-check reference answers; and production experience with DISAI_Conta, used to choose the failure modes. No code from sat-mcp or DISAI_Conta is included.
- **Built during the hackathon:** everything in this repository.
- **Sources:** the rules come from public SAT and DOF documents (Anexo 20 and its filling guides, the Complemento de Pagos 2.0 guide and error matrices, RMF 2026, CFF, LISR, RLISR, the Esquema de cancelación de CFDI, the employment-subsidy decree of DOF 31-12-2025, INEGI's 2026 UMA). They are cited in `rulebook/README.md` and in each task spec; they are not redistributed here. All data is synthetic.

## AI use
<!-- AUTHOR: to be written by the author in their own words. Facts to cover: Claude Code drafted the harness, graders, generators, tests and the first versions of task specs and this README from the author's choices; the author chose the domain and failure modes, decided every ambiguous rule (recorded in each task's "Open questions for the author"), verified the rulebook and every reference answer against the SAT primary documents, and checked every model failure in the reported runs against those sources. -->
