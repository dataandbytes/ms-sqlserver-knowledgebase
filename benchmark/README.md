# Benchmark: do the skills help?

The same model answers 15 T-SQL tasks twice: once on its own, and once with the skills installed. Every answer then runs on a real SQL Server and passes or fails on what it does, not on how it looks.

## Method

- **Same conditions.** Both runs use Claude Code with the same prompt, model and tools (`Skill` and `Read`), in an empty folder without user settings. The only difference is the plugin.
- **The prompt never mentions the skills.** The model has to decide to use them, as it would in real work. The report counts how often it read a topic.
- **Graded by behaviour.** Checks look at returned rows, objects created and, for some tasks, live behaviour: two workers claiming jobs at once, a tenant trying to write another tenant's row, a split rerun after rows are deleted.
- **The grader is tested.** Each task has a known right answer and a wrong one that makes a common mistake. `self-test` requires the first to pass and the second to fail, and CI runs it on SQL Server 2022 and 2025.
- **Repeated.** Each task is asked three times per model by default, because answers vary.

## First result: no measurable improvement

Run on 24 December 2026, before any topic or task was changed in response. See the [full report](results/report.md) and every [saved answer](results/answers.jsonl).

| Model | Without skills | With skills | Answers that read a topic |
|---|---|---|---|
| Claude Haiku 4.5 | 21 of 45 | 23 of 45 | 7 of 45 |
| Claude Sonnet 4.6 | 38 of 45 | 38 of 45 | 42 of 45 |

Both differences are within noise. Reading the failed answers shows three causes:

1. **Haiku rarely opens the skills.** It read a topic in 7 of 45 answers. On `tenant_security`, the one task where it read one every time, it went from 0 of 3 to 3 of 3.
2. **Two topics leave out the detail that matters.** The gaps and islands topic does not cover session timeouts, where `DATEDIFF(MINUTE, ...) > 30` counts minute boundaries instead of elapsed time, and 11 of the 12 answers to `sessions` made that mistake (the other failed with a SQL error). The temporal tables topic does not say that `AS OF` rejects a column.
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

`generate` uses your Claude account: 15 tasks, 2 versions, 2 models and 3 repeats make 180 answers. It saves each one to `results/answers.jsonl` and carries on where it stopped. `grade` writes `results/report.md`.

Model answers are untrusted code. Each one runs in its own new database, as a user without server permissions, and the database is dropped afterwards.
