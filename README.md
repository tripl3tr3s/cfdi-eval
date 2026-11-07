# CFDI 4.0 Rule-Application Eval

Can a frontier model, asked directly with no rules in its context, apply current Mexican e-invoicing and payroll rules precisely enough that an accountant could file its answer? Five expert-built tasks (T8-T12) say: not yet. Models get almost every field right and still fail, on rules that changed recently and on documents that look wrong but are valid.

**Video walkthrough (5 minutes):** https://www.loom.com/share/0f3e8bc819614aa78560eea0304915a5

**Short description:** This eval tests whether frontier models can apply current Mexican e-invoicing (CFDI 4.0) and payroll tax rules precisely enough for an accountant to file their answer. It has five expert-built tasks: auditing 22 invoices, a three-currency payment, 13 cancellation requests, invoices for sales to the general public, and December 2026 payroll ISR. Deterministic code grades them, and it was tested against 42 wrong answers and 26 SAT-valid alternatives. I tested GPT-6.1 Sol, Claude Opus 5.5, Grok 4.7, Claude Sonnet 5.5 and DeepSeek V4 Pro, three tries per task. Without the rules, pass rates range from 80% (Sol) to 0% (DeepSeek), even though the models get 81% to 99% of the graded fields right, and in CFDI work one wrong field means a rejected invoice. The same traps catch models from different vendors, and the most-failed audit item is a valid invoice that the models "correct". With the current rules in the prompt, 24 of 25 tries pass: frontier models know how CFDI rules work, but not which rules are current.

Mexican tax terms are explained in the [Glossary](#glossary).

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
- **With the rulebook** is the same task with the relevant rules in the prompt, one trial per task. It shows whether a failure goes away once the rule is stated (missing knowledge) or persists (faulty application). What the rulebook contains, and what a pass with it does and does not show, is described under [Main failure mode and hot take](#main-failure-mode-and-hot-take).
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
- **Every legal answer passes.** 26 variants for T8-T12 (47 in all) that SAT's own rules accept: truncated instead of rounded totals, an amount at the edge of SAT's cross-currency tolerance, either of two legal procedures for a nominative request, the overtime cap read as five minimum wages (the LISR 93-I text) or five UMA, a minimum-wage worker's aguinaldo exempt in full or up to 30 UMA, the subsidy computed from the decree's operative text or from its preamble. Each must pass. Where the law allows more than one answer, the grader accepts all of them, so no model fails for not guessing the author's choice.
- **Malformed answers fail cleanly:** unparsable JSON, wrong shapes, NaN amounts, extra tax lines, unrelated JSON after the answer.
- **The inputs are checked:** the prompts contain no answer values, every synthetic CFDI's totals add up, the no-rulebook prompt does not give away the facts a task tests (such as the 2026 subsidy figures), and each T8 CFDI differs from its correct version exactly at the fields the reference lists (`tests/test_inputs.py`).

313 tests in all: `.venv/bin/python -m pytest -q`.

One false fail was found this way and fixed. In an early pilot Haiku answered PPD with FormaPago 99 for a cheque due in the month of issue; the grader expected PUE, but the same-month option is voluntary (RMF 2.7.1.39), so both are legal. Since then every grader accepts every legally valid answer, and every model failure in the reported runs was checked against the primary source before being counted as a model error (see the task notes below).

## What the models got wrong
After each task's id and title, the brackets give the trials **passed without** the rulebook, **out of 3**, in the order s = Sol / o = Opus / g = Grok / sn = Sonnet / d = DeepSeek. *Full transcripts are in [`results/raw/final-1/transcripts/`](results/raw/final-1/transcripts/index.md).*

- **T8, CFDI audit (s-0 / o-2 / g-0 / sn-0 / d-0).** The trap that caught the most models is, to my surprise, a valid document. F03 is paid by cheque in the month of issue and filed as PUE, which RMF 2.7.1.39 allows. Grok and Sonnet "corrected" it in all three trials, DeepSeek in two, Opus in one ([Opus t1](results/raw/final-1/transcripts/claude-opus-5-5/T8.norules.t1.md)). Sol's only failure in the whole run is here, the same in all three trials: it accepted a TasaOCuota of `0.16` that the catalog requires as `0.160000` ([Sol t0](results/raw/final-1/transcripts/openai_gpt-6.1-sol/T8.norules.t0.md)). Sonnet also missed planted errors (a missing EquivalenciaDR, a payment CFDI issued late), and Grok flagged EquivalenciaDR and TipoCambioP on payment CFDIs that were correct.
- **T9, multi-currency payment (s-3 / o-1 / g-3 / sn-1 / d-0).** DeepSeek clearly underperformed here: it inverted the EquivalenciaDR in all three trials (0.0549 for the MXN invoice instead of 18.2), exactly the trap T9 was built for. Every other model made the legal choices right; their failures are arithmetic at the fourth to sixth decimal: Opus computed a correct BaseDR of 261.715774 for the 0% line, then divided it by the EquivalenciaDR and wrote 301.980124 instead of 301.979739 ([Opus t0](results/raw/final-1/transcripts/claude-opus-5-5/T9.norules.t0.md)).
- **T10, cancellations (s-3 / o-2 / g-0 / sn-0 / d-0).** The near miss: Grok's second trial got 77 of 78 fields right ([Grok t1](results/raw/final-1/transcripts/x-ai_grok-4.7/T10.norules.t1.md)). The field it missed is the shared trap. The 1,000.00 threshold that waives the receiver's acceptance does not cover payment CFDIs (RMF 2.7.1.35). Grok and Sonnet missed it in all three trials, Opus in one. R12, a diesel shipment with Carta Porte, needs the receiver's explicit acceptance (RMF 2.7.1.34). Opus and Grok answered that it can no longer be cancelled at all. The closest real rule is RMF 2.7.7.1.6, which makes fuel CFDIs with Carta Porte uncancellable once the trip starts, but only CFDIs de tipo traslado; R12 is an ingreso. Opus wrote that it "could not confirm the exact rule text" ([Opus t2](results/raw/final-1/transcripts/claude-opus-5-5/T10.norules.t2.md)). Sonnet applied an older three-day window (RMF 2026, 2.7.1.35-IX, allows only the next business day) and invented an explicit-acceptance rule for prior-year CFDIs.
- **T11, global invoices (s-3 / o-0 / g-0 / sn-0 / d-0).** The form of payment of a global CFDI is that of the largest single ticket (Guía de llenado del CFDI global). Opus, Grok, Sonnet and DeepSeek missed it in every trial. All four also got the nominative-invoice procedures (S5, S6) wrong (Grok in two of three trials): they issued before cancelling, or used a substitution where only a credit note is allowed for fuel. Opus also split the former-RIF sales into two concepts.
- **T12, payroll ISR (s-3 / o-3 / g-0 / sn-0 / d-0).** Stale knowledge. Grok applied a subsidy limit older than the DOF 31-12-2025 decree, so two employees got no subsidy. Sonnet used an older subsidy amount (555.97 instead of 535.65), paid the unused subsidy in cash (no longer allowed), and in one trial taxed half the overtime of a minimum-wage worker, which LISR 93-I exempts in full.
- **DeepSeek** also wrote 00000 or N/A as the global invoice's receiver postal code (it must be the issuer's LugarExpedicion) and, on T12, got the subsidy wrong in every trial.
- **With the rulebook**, every one of these traps was solved, by every model including DeepSeek. The single failure was Sonnet's T9, where one withheld amount was 1976.694979, one millionth below SAT's accepted range.

## Main failure mode and hot take

The main failure mode is that frontier models know how CFDI rules work but not which rules are current, and they apply outdated or misapplied rules with confidence. What surprised me most: the most-failed audit item was a valid invoice the models "corrected".

As I expected, the gap closes once the rules are in front of the models. For the upper-bound condition the model gets [rulebook/README.md](rulebook/README.md): 56 rules in nine areas (identity, payment method, Complemento de Pagos, related CFDIs, cash-basis IVA, decimals, global invoices, cancellations, payroll). Each rule paraphrases a primary source (Anexo 20 and its guides, RMF 2026, CFF, LISR, the DOF 31-12-2025 subsidy decree) and cites it; I checked each one against that source manually. The rulebook was written alongside the tasks, so it covers every rule a task depends on, with the exceptions as the law states them and the 2026 figures like the UMA-based government subsidy and tariff limits. It contains no task data and no answers: no names, dates, amounts or task IDs, and every task receives the same full text, so the model must pick out the relevant rules and apply them to the case itself (business days and holidays, which ticket is largest, the ISR calculation).

24 of 75 trials pass without the rules and 24 of 25 with them (DeepSeek 0 of 15 without, 5 of 5 with); the one failure with the rules is arithmetic.

What it measures: whether a model can apply current rules once they are in front of it. It is an upper bound, not a retrieval test; a model given the full RMF and LISR would have to find these rules first.

What makes these failures worth my attention is that they are not one vendor's quirk, and they are not random either: the same traps caught models from different companies. The global-invoice payment method was missed in every try by Opus, Grok, Sonnet and DeepSeek, and two more traps (the same-month PUE invoice in T8 and the $1,000 payment-CFDI exception in T10) each caught three of the five vendors. The most-failed item in the audit task is a valid invoice that most models "corrected", and an audit assistant that flags legal documents costs an accountant as much time as one that misses errors. Field accuracy hides all of this. The models got 92% to 99% of the graded fields right yet passed between 0% and 80% of the tasks, and 11 of the 36 failed tries came down to a single document, request or employee. In CFDI work one wrong field means a rejected invoice, a refused cancellation or under-withheld tax, and even formatting counts: GPT-6.1 Sol's only failure, writing a tax rate as 0.16 instead of 0.160000, is an invoice SAT rejects (FAQ 40, error CFDI40179). Consistency matters as much as accuracy. Sol made that same error in all three tries, a fixed belief rather than noise, while Opus passed four of the five tasks at least once but only one of them in all three tries (pass@3 80%, pass^3 20%). A model that is right only some of the time cannot be left to work unsupervised.

The runs also show what does not close the gap and what might. More compute did not: Grok 4.7 cost five times as much per run as Sol and took a median of 12 minutes per answer, for a quarter of Sol's pass rate. With the rulebook, every model except Sonnet got cheaper (Grok by 41%), because knowing the rule saves reasoning. What remained with the rules in hand was arithmetic at six decimals (Sonnet's withheld VAT, one millionth outside SAT's range; earlier, an Opus division slip), which points to giving models a calculator or code tool rather than more reasoning time. The models' own hedging is a second lever: Opus and Sonnet wrote that they could not confirm the rule right before answering wrong, a signal a deployment could use to route the case to a person or to look the rule up. Deployment settings matter too. At a 32,000-token output limit DeepSeek V4 Pro was cut off before writing an answer; at 128,000 it used up to 81,000 tokens, then passed every task with the rulebook and none without it. These findings come with clear limits. Five tasks and three tries per model give wide confidence intervals, so close rankings are not settled. DeepSeek ran with a higher token limit than the others, and Grok's provider ignored the limit. Costs are the providers' prices in November 2026. The patterns held across five vendors, but the exact numbers should be read as a first measurement, not a final ranking.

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
The reported runs were made on 2026-11-04 and 2026-11-05 with Python 3.12.12 and anthropic 2.4.0 (recorded in each run's `run_config.jsonl`, with the git commit); every provider served exactly the requested model id, recorded per sample. Python 3.10+. OpenRouter and mock runs use the standard library only; Anthropic API runs need the `anthropic` SDK (pinned in `requirements.txt`). Tests need pytest.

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
- T9 computes each tax base from the registered ImpPagado, following RMF 2.7.1.32 ("el monto del pago se aplicará proporcionalmente"). Some models used the unrounded payment amount instead (1,758.730952 rather than 1,758.73 on the EUR invoice). SAT's validator only requires a base above zero, so the grader applies the author's reading here rather than a SAT validation rule. No pass/fail verdict depends on it: every trial that used the unrounded amount also fails on other fields.
- T12 states that the employer does not use the optional RLISR art. 174 procedure for annual payments, so the task tests the art. 96 withholding only.
- The tasks are synthetic. They reproduce situations from the author's practice and from production failures, not real taxpayers' documents.

## Provenance
- **Existed before the hackathon:** the author's ai-reliability-eval-lab (methods reused here: reference and counterexample grader tests, pass^k, Wilson intervals); the sat-mcp server, used only to cross-check reference answers; and production experience with DISAI_Conta, used to choose the failure modes. No code from sat-mcp or DISAI_Conta is included.
- **Built during the hackathon:** everything in this repository.
- **Sources:** the rules come from public SAT and DOF documents (Anexo 20 and its filling guides, the Complemento de Pagos 2.0 guide and error matrices, RMF 2026, CFF, LISR, RLISR, the Esquema de cancelación de CFDI, the employment-subsidy decree of DOF 31-12-2025, INEGI's 2026 UMA). They are cited in `rulebook/README.md` and in each task spec; they are not redistributed here. All data is synthetic.
- **Licences:** the sources are official publications of the Mexican federal government (SAT, DOF, INEGI), freely available on their websites; this repository cites them and quotes only short passages. Every company, person, RFC, UUID and amount in the tasks is invented, so no third-party data is included.

## AI use
Claude Code, running inside Herdr, drafted the harness, graders, generators, tests, the first version of each task spec and this README, following my choices; I reviewed and approved every part. I chose the domain and the failure modes, decided every ambiguous rule (recorded in each task's "Open questions for the author"), verified the rulebook and every reference answer against SAT's primary documents, and checked every model failure in the reported runs against those sources. Claude Code drafted the per-task notes and the hot-take paragraphs from the verified failures; I reviewed and edited them and checked every claim against the results and transcripts. Claude Code also ran a second check of every new failure against the primary sources, alongside mine.

## Glossary
Field names (MetodoPago, FormaPago…) are the attribute names in the CFDI XML, kept in Spanish as SAT defines them.

**Institutions and sources**
- **SAT**: Servicio de Administración Tributaria, Mexico's federal tax authority. It defines the CFDI format and stamps every invoice.
- **DOF**: Diario Oficial de la Federación, the official gazette where laws, decrees and exchange rates are published.
- **CFF**: Código Fiscal de la Federación, the Federal Tax Code (invoicing duties, cancellation deadlines, liability).
- **LISR / RLISR**: the Income Tax Law and its regulation.
- **RMF**: Resolución Miscelánea Fiscal, SAT's yearly rulebook of detailed rules (for example rule 2.7.1.35). It is reissued every year, which is why rules change often.
- **Anexo 20**: the CFDI 4.0 technical standard, with SAT's filling guides (*guías de llenado*) and error matrices.
- **Esquema de cancelación**: SAT's document describing the cancellation procedure and the cancellation reasons.
- **INEGI**: the national statistics institute, which publishes the UMA.

**Taxes and amounts**
- **IVA**: value-added tax (16% general rate; 0% and exempt lines also exist).
- **ISR**: income tax. In payroll, the employer withholds it monthly.
- **UMA**: Unidad de Medida y Actualización, the reference unit that tax limits are expressed in (2026: $117.31 a day, $3,566.22 a month).
- **Employment subsidy** (*subsidio para el empleo*): a monthly credit against low earners' payroll ISR, redefined by the DOF 31-12-2025 decree.
- **Aguinaldo**: the legally required year-end bonus, paid in December and partly tax-exempt.

**Documents**
- **CFDI**: Comprobante Fiscal Digital por Internet, the XML e-invoice stamped by SAT. Types: *ingreso* (income/sale), *egreso* (credit note), *traslado* (goods in transit), *pago* (payment receipt) and *nómina* (payroll).
- **Complemento de Pagos 2.0**: the add-on that turns a CFDI into a payment receipt, issued for each payment against an invoice paid later.
- **Global CFDI** (*factura global*): one CFDI covering a period's sales to the general public, issued to the generic RFC XAXX010101000.
- **Carta Porte**: the add-on that documents goods being transported.
- **RFC**: the taxpayer ID.
- **CSF**: Constancia de Situación Fiscal, SAT's certificate of a taxpayer's registered name, address and tax regime.
- **RESICO / RIF**: the simplified tax regime for small taxpayers (since 2022) and the former small-business regime it replaced.

**CFDI fields used in the results**
- **MetodoPago PUE / PPD**: paid in full at issue (*pago en una sola exhibición*) vs paid later or in instalments (*pago en parcialidades o diferido*).
- **FormaPago**: how it was paid (01 cash, 03 transfer, 04 credit card…). 99 means "to be defined" and is used with PPD.
- **TasaOCuota**: the tax rate, written with six decimals from SAT's catalog (0.160000).
- **TipoCambio**: the exchange rate, in pesos per unit of foreign currency.
- **EquivalenciaDR**: in a payment receipt, how many units of the invoice's currency equal one unit of the payment's currency.
- **ImpPagado, BaseDR, BaseP**: in a payment receipt, the amount applied to one invoice, and the tax bases at the invoice level and the payment level.
- **LugarExpedicion**: the postal code where the CFDI is issued.
- **Motivo**: the cancellation reason. 01 errors with a replacement, 02 errors without one, 03 the operation did not happen, 04 a nominative invoice related to a global CFDI.
