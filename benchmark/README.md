# Benchmark: do the skills help?

The same model answers each T-SQL task twice: once on its own, and once with the skills installed. Every answer then runs on a real SQL Server and passes or fails on what it does, not on how it looks.

## Method

- **Same conditions.** Both runs use Claude Code with the same prompt, model and tools (`Skill` and `Read`), in an empty folder without user settings. The only difference is the plugin.
- **The prompt never mentions the skills.** The model has to decide to use them, as it would in real work. The report counts how often it read a topic.
- **Graded by behaviour.** Checks look at returned rows, objects created and, for some tasks, live behaviour: two workers claiming jobs at once, a tenant trying to write another tenant's row, a split rerun after rows are deleted.
- **The grader is tested.** Each task has a known right answer and a wrong one that makes a common mistake. `self-test` requires the first to pass and the second to fail, and CI runs it on SQL Server 2022 and 2025.
- **One behaviour on every server.** Databases use compatibility level 160 (SQL Server 2022), the version the results were measured on.
- **Repeated.** Each task is asked three times per model by default, because answers vary.

## Round 2: the corrected skills help

Run on 24 December 2026 on 15 new tasks. Reports: [Claude](results/round-2/report.md) and [local models](results/round-2-local/report.md).

| Model | Without skills | With skills | Tasks better / worse | p by task |
|---|---|---|---|---|
| Claude Sonnet 4.6 | 38 of 45 | 45 of 45 | 3 / 0 | 0.25 |
| Claude Haiku 4.5 | 22 of 45 | 28 of 45 | 5 / 1 | 0.19 |
| Qwen3 14B | 10 of 45 | 22 of 45 | 5 / 0 | 0.06 |
| Gemma 2 9B | 4 of 45 | 9 of 45 | 4 / 1 | 0.31 |
| Average of the four | | | 9 / 1 | 0.006 |

[significance.py](significance.py) calculates the last two columns. No model is conclusive alone; the evidence is that all four move the same way.

**What was done to keep it fair**

1. The skills were corrected using round 1 only, then frozen in commit `e7120c2`.
2. Subjects were drawn by a shuffle seeded with that commit's hash, and taken in order. [tasks_round2.py](tasks_round2.py) lists the subjects that were skipped and why.
3. The tasks were committed (`66d9705`) before any answer was collected, and neither they nor the skills changed until all answers were in.

The skills have been corrected further since then, after a review of the performance and administration topics. The published scores describe commit `e7120c2`, not the current text, and have not been measured again.

**What to keep in mind**

- Sonnet's gain comes from three tasks. One of them, `claim_with_timeout`, resembles the round 1 task `queue_claim`, whose failure led to one of the checks added to the skills.
- Haiku still read no topic in 18 of 45 answers.
- Skills cost more. Sonnet used about twice as much, at list prices, with them as without.
- The local models cannot open skills. They were given the skill's checklist and the topic each task was drawn from, so retrieval was not tested. Qwen3 ran with thinking turned off.

## Round 1: no measurable improvement

Run on 24 December 2026, before any topic or task was changed in response. See the [full report](results/report.md) and every [saved answer](results/answers.jsonl).

| Model | Without skills | With skills | Answers that read a topic |
|---|---|---|---|
| Claude Haiku 4.5 | 21 of 45 | 23 of 45 | 7 of 45 |
| Claude Sonnet 4.6 | 38 of 45 | 38 of 45 | 42 of 45 |

Both differences are within noise. Reading the failed answers shows three causes:

1. **Haiku rarely opens the skills.** It read a topic in 7 of 45 answers. On `tenant_security`, the one task where it read one every time, it went from 0 of 3 to 3 of 3.
2. **The topics had wrong or missing details.** The gaps and islands topic used `DATEDIFF(MINUTE, ...) > 30` for session timeouts, which counts minute boundaries instead of elapsed time, and 11 of the 12 answers to `sessions` made that mistake (the other failed with an SQL error). The temporal tables topic did not say that `AS OF` rejects a column.
3. **Sonnet already knows most of this.** It passed 11 of the 15 tasks every time without help, so those tasks cannot show an improvement. The skills did help on `directquery_summary`, from 1 of 3 to 3 of 3, but three other tasks each dropped by one answer.

These explanations came after seeing the results, so they are ideas to test, not findings. Fixing the topics and rerunning the same tasks would favour the skills. A fair retest needs new tasks written before the fixes are measured.

## Limits

- The tasks were written by the authors of the skills, in areas the skills cover. The result shows whether the skills help with those problems, not with T-SQL in general.
- Fifteen tasks is a small set. Repeats of a task are not independent, so the real uncertainty is wider than the interval in the report.
- Two tasks also have a static rule, because behaviour alone cannot show the problem: functions newer than the SQL Server version in the prompt, and a missing `NOEXPAND`.

Do not change a task or a check after seeing the results without saying so in the report. Tuning them until the skills win would make the number worthless.

## Run it

You need Claude Code, signed in, plus Python with `pyodbc` and a login that can create databases on a **test** SQL Server 2022 or later. Set `MSSQL_CONNECTION` first.

```bash
python benchmark/run.py self-test
python benchmark/run.py generate --models haiku sonnet --repeats 3
python benchmark/run.py grade
```

Add `--round 2` to each command for the second set of tasks. With [Ollama](https://ollama.com) running, `--models ollama:qwen3:14b --out benchmark/results/round-2-local` tests a local model.

`generate` uses your Claude account: 15 tasks, 2 versions, 2 models and 3 repeats make 180 answers. It saves each one to `results/answers.jsonl` and carries on where it stopped. `grade` writes `results/report.md`.

Model answers are untrusted code. Each one runs in its own new database, as a user without server permissions, and the database is dropped afterwards.
