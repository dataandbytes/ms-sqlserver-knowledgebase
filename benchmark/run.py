"""Measure whether the skills improve the SQL that a model writes.

    python benchmark/run.py self-test                  prove that the grader works
    python benchmark/run.py generate --models haiku    ask Claude Code, with and without the skills
    python benchmark/run.py grade                      run every answer on SQL Server and write the report

Answers are untrusted code. Each one runs in its own new database, which is dropped
afterwards, as a database user without a login, so it has no server permissions.
Grading needs a login that can create databases on SQL Server 2022 or later. Use a
test server.
"""
import argparse
import concurrent.futures
import datetime as dt
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import uuid
from collections import defaultdict
from pathlib import Path

import tasks
import tasks_round2

ROOT = Path(__file__).resolve().parent.parent
RESULTS = Path(__file__).resolve().parent / "results"
ARMS = ("baseline", "skills")
TASKS = tasks.TASKS   # replaced by --round 2
GO = re.compile(r"^[ \t]*GO[ \t]*;?[ \t]*$", re.I | re.M)
BLOCK = re.compile(r"```(?:sql|tsql|t-sql)[^\n]*\n(.*?)```", re.I | re.S)
INSTRUCTIONS = (" Reply with the complete T-SQL in exactly one ```sql code block and no other code blocks. "
                "Do not include sample data or test queries.")


# ---------------------------------------------------------------- grading
class Context:
    """One throwaway database, an owner connection and restricted candidate connections."""

    def __init__(self, connection_string, task, sql):
        import pyodbc
        pyodbc.pooling = False   # restricted sessions must never be reused
        self.pyodbc, self.connection_string, self.sql = pyodbc, connection_string, sql
        self.name, self.results, self.open = f"bench_{uuid.uuid4().hex}", [], []
        self.owner = self._cursor(True)
        self.owner.execute(f"CREATE DATABASE [{self.name}]")
        try:
            self.owner.execute(f"USE [{self.name}]")
            # Grade with SQL Server 2022 behaviour everywhere. At level 170, SQL Server 2025
            # optimizes optional parameters itself, so one known wrong answer performs well.
            self.owner.execute(f"ALTER DATABASE [{self.name}] SET COMPATIBILITY_LEVEL = 160")
            self.owner.execute("CREATE USER candidate WITHOUT LOGIN; ALTER ROLE db_owner ADD MEMBER candidate;")
            if task.setup:
                self.owner.execute(task.setup)
                while self.owner.nextset():
                    pass
        except Exception:
            self.close()
            raise

    def _cursor(self, autocommit):
        connection = self.pyodbc.connect(self.connection_string, autocommit=True, timeout=10)
        connection.timeout = 30
        self.open.append(connection)
        cursor = connection.cursor()
        if getattr(self, "owner", None):
            cursor.execute(f"USE [{self.name}]")
            cursor.execute("SET DATEFIRST 1")   # not the US default, so hidden assumptions show
            cursor.execute("EXECUTE AS USER = 'candidate' WITH NO REVERT")
        connection.autocommit = autocommit
        return cursor

    def connect(self, autocommit=True):
        return self._cursor(autocommit)

    @staticmethod
    def fetch(cursor, sql):
        sets = []
        cursor.execute(sql)
        while True:
            if cursor.description:
                sets.append([tuple(r) for r in cursor.fetchall()])
            if not cursor.nextset():
                return sets

    def run_again(self):
        cursor = self.connect()
        self.results = [s for batch in GO.split(self.sql) if batch.strip() for s in self.fetch(cursor, batch)]

    def fails(self, cursor, sql):
        try:
            cursor.execute(sql)
            return False
        except self.pyodbc.Error:
            return True

    def all(self, sql):
        return [tuple(r) for r in self.owner.execute(sql).fetchall()]

    def one(self, sql):
        return self.all(sql)[0]

    def value(self, sql):
        return self.one(sql)[0]

    def close(self):
        for connection in self.open[1:]:
            connection.close()
        self.owner.execute("USE master")
        self.owner.execute(f"ALTER DATABASE [{self.name}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE")
        self.owner.execute(f"DROP DATABASE [{self.name}]")
        self.open[0].close()


def grade(connection_string, task, sql):
    """Return None if the answer passes, otherwise the reason it fails."""
    if not sql:
        return "no SQL block in the answer"
    context = Context(connection_string, task, sql)
    try:
        context.run_again()
        return task.check(context)
    except context.pyodbc.Error as exc:
        return "SQL error: " + re.sub(r"\[[^\]]*\]", "", str(exc.args[-1])).split(" (SQL")[0].strip()[:300]
    finally:
        context.close()


def self_test(args):
    jobs = [(t, kind, getattr(t, kind)) for t in TASKS for kind in ("right", "wrong")]
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        reasons = list(pool.map(lambda j: grade(args.connection, j[0], j[2]), jobs))
    bad = 0
    for (task, kind, _), reason in zip(jobs, reasons):
        ok = (reason is None) == (kind == "right")
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {task.id:22} {kind:5} {reason or 'passes'}"[:190])
    print(f"{len(TASKS)} tasks, {bad} grader problem(s)")
    return 1 if bad else 0


# ---------------------------------------------------------------- generation
def ask_local(job, args):
    """Ask a model served by Ollama. It cannot open skills, so the `skills` arm puts the
    skill's checklist and the topic that the task was drawn from straight into the prompt."""
    task, arm, model, repeat = job
    prompt, topics = task.prompt + INSTRUCTIONS, []
    if arm == "skills":
        topics = [tasks_round2.TOPICS[task.id]]
        skill, topic = topics[0].split("/")
        folder = ROOT / "skills" / skill
        checks = (folder / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[2].partition("## Check before answering")[2]
        text = (folder / "references" / f"{topic}.md").read_text(encoding="utf-8").split("---", 2)[2]
        prompt = f"Reference material:\n{checks.partition('## Topics')[0]}\n{text}\n\nTask:\n{prompt}"
    record = {"task": task.id, "arm": arm, "model": model, "repeat": repeat, "topics": topics}
    body = {"model": model.removeprefix("ollama:"), "stream": False, "think": False,
            "messages": [{"role": "user", "content": prompt}], "options": {"num_ctx": 16384, "seed": repeat, "num_predict": 4096}}
    request = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            answer = json.load(response)
    except OSError as exc:
        return {**record, "error": str(exc)}
    blocks = BLOCK.findall(answer["message"]["content"])
    return {**record, "sql": max(blocks, key=len).strip() if blocks else "", "prompt_tokens": answer.get("prompt_eval_count"),
            "seconds": round(answer.get("total_duration", 0) / 1e9, 1)}


def ask(job, args, plugin):
    task, arm, model, repeat = job
    if model.startswith("ollama:"):
        return ask_local(job, args)
    command = [shutil.which("claude") or "claude", "-p", "--model", model,
               "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence",
               "--tools", "Skill,Read", "--allowedTools", "Skill,Read",
               "--output-format", "stream-json", "--verbose"]
    if arm == "skills":
        command += ["--plugin-dir", str(plugin)]
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_", "MSSQL_"))}
    record = {"task": task.id, "arm": arm, "model": model, "repeat": repeat}
    with tempfile.TemporaryDirectory() as empty:
        try:
            output = subprocess.run(command, cwd=empty, env=env, capture_output=True, text=True, encoding="utf-8",
                                    input=task.prompt + INSTRUCTIONS, timeout=args.timeout).stdout
        except subprocess.TimeoutExpired:
            return {**record, "error": "timed out"}
    topics, skills, final = [], [], None
    for line in output.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            record["model_id"] = event.get("model")
        if event.get("type") == "assistant":
            for block in event["message"]["content"]:
                if block["type"] == "tool_use" and block["name"] == "Skill":
                    skills.append(str(block["input"].get("skill", "")).split(":")[-1])
                path = str(block.get("input", {}).get("file_path", "")).replace("\\", "/") if block["type"] == "tool_use" else ""
                if "/references/" in path:
                    topics.append("/".join(path.split("/")[-3::2]))
        if event.get("type") == "result":
            final = event
    if not final or final.get("is_error"):
        return {**record, "error": str((final or {}).get("result", "no result"))[:300]}
    blocks = BLOCK.findall(final["result"])
    return {**record, "sql": max(blocks, key=len).strip() if blocks else "", "topics": topics, "skills": skills,
            "cost_usd": final.get("total_cost_usd"), "seconds": round(final.get("duration_ms", 0) / 1000, 1)}


def generate(args):
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "answers.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            done.add((r["task"], r["arm"], r["model"], r["repeat"]))
    selected = [t for t in TASKS if not args.tasks or t.id in args.tasks]
    jobs = [(t, arm, model, n) for n in range(1, args.repeats + 1) for t in selected for model in args.models
            for arm in args.arms if (t.id, arm, model, n) not in done]
    print(f"{len(jobs)} answers to collect, {len(done)} already saved")
    failures = 0
    with tempfile.TemporaryDirectory() as folder, concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        plugin = Path(folder) / "plugin"   # only the skills, so the model cannot read the benchmark answers
        for part in (".claude-plugin", "skills"):
            shutil.copytree(ROOT / part, plugin / part)
        futures = [pool.submit(ask, job, args, plugin) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            record = future.result()
            if "error" in record:   # not saved, so the next run tries it again
                failures += 1
                print(f"error {record['task']} {record['arm']} {record['model']}: {record['error']}")
                if failures >= 3:
                    print("Stopping after repeated errors")
                    pool.shutdown(cancel_futures=True)
                    break
                continue
            with path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            print(f"saved {record['task']} {record['arm']} {record['model']} #{record['repeat']}")
    return 1 if failures else 0


# ---------------------------------------------------------------- report
def interval(passed, total):
    """95% Wilson interval, in percent."""
    z, p = 1.96, passed / total
    middle, spread = p + z * z / (2 * total), z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    return f"{100 * (middle - spread) / (1 + z * z / total):.0f} to {100 * (middle + spread) / (1 + z * z / total):.0f}%"


def grade_answers(args):
    answers = [json.loads(line) for line in (RESULTS / "answers.jsonl").read_text(encoding="utf-8").splitlines()]
    for answer in answers:   # report the exact model, not the alias
        answer["model"] = answer.get("model_id") or answer["model"]
    by_id = {t.id: t for t in TASKS}
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        reasons = list(pool.map(lambda a: grade(args.connection, by_id[a["task"]], a["sql"]), answers))
    groups, failures = defaultdict(list), []
    for answer, reason in zip(answers, reasons):
        groups[answer["model"], answer["arm"], answer["task"]].append(reason is None)
        if reason:
            failures.append((answer["model"], answer["arm"], answer["task"], answer["repeat"], reason))
    models = sorted({a["model"] for a in answers})
    lines = ["# Benchmark results", "",
             f"Generated {dt.date.today()} by `benchmark/run.py grade`. "
             f"See the [method and limits]({'../../' if args.round == 2 else '../'}README.md).", "",
             "| Model | Without skills | With skills | Answers that read a topic |", "|---|---|---|---|"]
    for model in models:
        cells = []
        for arm in ARMS:
            flat = [p for (m, a, _), ps in groups.items() if (m, a) == (model, arm) for p in ps]
            cells.append(f"{sum(flat)} of {len(flat)} ({100 * sum(flat) / len(flat):.0f}%, 95% interval {interval(sum(flat), len(flat))})"
                         if flat else "not run")
        used = [bool(a["topics"]) for a in answers if a["model"] == model and a["arm"] == "skills"]
        lines.append(f"| {model} | {cells[0]} | {cells[1]} | {sum(used)} of {len(used)} |")
    header = "| Task | Area |" + "".join(f" {m}, without | {m}, with |" for m in models)
    lines += ["", "## By task", "", header, "|---|---|" + "---|" * (2 * len(models))]
    for task in TASKS:
        cells = [groups.get((m, a, task.id), []) for m in models for a in ARMS]
        lines.append(f"| {task.id} | {task.area} |" + "".join(f" {sum(c)}/{len(c)} |" if c else " |" for c in cells))
    lines += ["", "## Failed answers", ""]
    for model, arm, task, repeat, reason in sorted(failures):
        lines.append(f"- {model}, {arm}, {task} #{repeat}: {' '.join(reason.split())}")
    (RESULTS / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


def main():
    global TASKS, RESULTS
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["self-test", "generate", "grade"])
    parser.add_argument("--connection", default=os.environ.get("MSSQL_CONNECTION"))
    parser.add_argument("--models", nargs="+", default=["haiku", "sonnet"])
    parser.add_argument("--tasks", nargs="+", help="only these task ids")
    parser.add_argument("--round", type=int, choices=[1, 2], default=1, help="which set of tasks")
    parser.add_argument("--arms", nargs="+", choices=ARMS, default=list(ARMS))
    parser.add_argument("--out", type=Path, help="results folder, for trial runs that do not count")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=300, help="seconds per answer")
    args = parser.parse_args()
    if args.round == 2:
        TASKS, RESULTS = tasks_round2.TASKS, RESULTS / "round-2"
    RESULTS = args.out or RESULTS
    if args.round == 1 and any(m.startswith("ollama:") for m in args.models):
        parser.error("local models need --round 2, which records the topic for each task")
    if args.command == "generate":
        return generate(args)
    if not args.connection:
        parser.error("give --connection or set MSSQL_CONNECTION")
    return self_test(args) if args.command == "self-test" else grade_answers(args)


if __name__ == "__main__":
    sys.exit(main())
