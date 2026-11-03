# Run frontier-pilot-1

Pass rate is the mean over tasks of each task's pass rate; the interval resamples tasks (95%). pass@k and pass^k are unbiased estimates per task, averaged over tasks.

| Model | Condition | Trials/task | Pass rate (95% CI) | pass@k | pass^k | k | Mean score | Errors | Cost |
|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | norules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $0.71 |
| deepseek/deepseek-v4-pro-0813 | norules | 1 | 57% (14% to 86%) | 57% | 57% | 1 | 84% | 0 | $0.59 |
| google/gemini-4-argon | norules | 1 | 86% (57% to 100%) | 86% | 86% | 1 | 86% | 0 | $0.83 |
| openai/gpt-6.1-sol | norules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $0.13 |
| x-ai/grok-4.7 | norules | 1 | 100% (100% to 100%) | 100% | 100% | 1 | 100% | 0 | $0.68 |

## Per task

| Model | Condition | Task | Passed / n | Pass rate (Wilson 95%) | pass^k | Mean score | Parse errors | Truncated |
|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | norules | T1 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T2 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T3 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T4 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T5 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T6 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| claude-opus-5-5 | norules | T7 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T1 | 0 / 1 | 0% (0% to 79%) | 0% | 93% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T2 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T3 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T4 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T5 | 0 / 1 | 0% (0% to 79%) | 0% | 95% | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | norules | T6 | 0 / 1 | 0% (0% to 79%) | 0% | 0% | 1 | 1 |
| deepseek/deepseek-v4-pro-0813 | norules | T7 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| google/gemini-4-argon | norules | T1 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| google/gemini-4-argon | norules | T2 | 0 / 1 | 0% (0% to 79%) | 0% | 0% | 1 | 1 |
| google/gemini-4-argon | norules | T3 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| google/gemini-4-argon | norules | T4 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| google/gemini-4-argon | norules | T5 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| google/gemini-4-argon | norules | T6 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| google/gemini-4-argon | norules | T7 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T1 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T2 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T3 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T4 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T5 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T6 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| openai/gpt-6.1-sol | norules | T7 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T1 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T2 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T3 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T4 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T5 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T6 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |
| x-ai/grok-4.7 | norules | T7 | 1 / 1 | 100% (21% to 100%) | 100% | 100% | 0 | 0 |

## Most-failed fields

| Model | Condition | Task | Field | Failures |
|---|---|---|---|---|
| deepseek/deepseek-v4-pro-0813 | norules | T1 | R3.DomicilioFiscalReceptor | 1 |
| deepseek/deepseek-v4-pro-0813 | norules | T5 | EquivalenciaDR | 1 |
