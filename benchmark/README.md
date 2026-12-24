# Benchmark: do the skills help?

The same model answers 15 T-SQL tasks twice: once on its own, and once with the skills installed. Every answer then runs on a real SQL Server and passes or fails on what it does, not on how it looks.

## Method

- **Same conditions.** Both runs use Claude Code with the same prompt, model and tools (`Skill` and `Read`), in an empty folder without user settings. The only difference is the plugin.
- **The prompt never mentions the skills.** The model has to decide to use them, as it would in real work. The report counts how often it read a topic.
- **Graded by behaviour.** Checks look at returned rows, objects created and, for some tasks, live behaviour: two workers claiming jobs at once, a tenant trying to write another tenant's row, a split rerun after rows are deleted.
- **The grader is tested.** Each task has a known right answer and a wrong one that makes a common mistake. `self-test` requires the first to pass and the second to fail, and CI runs it on SQL Server 2022 and 2025.
- **Repeated.** Each task is asked three times per model by default, because answers vary.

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
