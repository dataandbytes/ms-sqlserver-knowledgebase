"""Check the knowledge base: links resolve, skills match topics, SQL parses.

SQL is sent to a real SQL Server with SET PARSEONLY ON, so nothing is executed.
Parsing catches bad syntax, reserved words, invalid options and missing GO
separators. Queries on system views are also compiled with
sp_describe_first_result_set, which catches columns that do not exist, again
without running them. Results, prose and user table names are not checked.

Fence tags, written after ```sql:
    fragment   deliberately incomplete or wrong; not checked
    2025       needs that SQL Server version or later; skipped on older servers

Variables a snippet leaves undeclared (for example @CustomerID supplied by the
caller) are treated as placeholders and declared automatically.

On SQL Server 2025, connect to a database that has PREVIEW_FEATURES = ON, or the
vector index examples will not parse.

Usage:
    python scripts/check_docs.py --links-only
    python scripts/check_docs.py --connection "Driver={ODBC Driver 17 for SQL Server};Server=localhost;Database=tempdb;Trusted_Connection=yes"

The connection string can also come from the MSSQL_CONNECTION variable.
"""
import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FENCE = re.compile(r"^```sql([^\n]*)\n(.*?)^```", re.M | re.S)
ANY_FENCE = re.compile(r"^```.*?^```", re.M | re.S)
LINK = re.compile(r"\]\(([^)\s]+)\)")
GO = re.compile(r"^[ \t]*GO[ \t]*(?:--[^\n]*)?$", re.I | re.M)
UNDECLARED = re.compile(r'Must declare the scalar variable "(@\w+)"')
# SQL Server on Linux rejects these valid Windows-only features while parsing:
# 16202 = unsupported option such as CODEPAGE, 7222 = non-SQL Server linked server
LINUX_ONLY_ERRORS = re.compile(r"\((16202|7222)\)")
YEAR_TO_MAJOR = {"2017": 14, "2019": 15, "2022": 16, "2025": 17}


def markdown_files():
    return sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)


def check_links():
    problems = []
    for path in markdown_files():
        text = ANY_FENCE.sub("", path.read_text(encoding="utf-8"))
        for target in LINK.findall(text):
            if re.match(r"[a-z]+:|#", target):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                problems.append(f"{path.relative_to(ROOT).as_posix()}: broken link {target}")
    return problems


def parse_error(cursor, batch):
    """Return the first parse error in a batch, or None."""
    import pyodbc

    declared = []
    while True:
        prefix = "".join(f"DECLARE {v} INT; " for v in declared)
        try:
            cursor.execute(prefix + batch)
            while cursor.nextset():
                pass
            return None
        except pyodbc.Error as exc:
            message = str(exc.args[-1])
            if LINUX_ONLY_ERRORS.search(message):
                return None
            missing = UNDECLARED.search(message)
            if missing and missing.group(1) not in declared:
                declared.append(missing.group(1))
                continue
            return clean(exc)


def system_query_errors(cursor, block):
    """Yield (line offset, error) for SELECTs on system views that do not compile."""
    import pyodbc

    for match in re.finditer(r"[^;]+", block):
        query = re.sub(r"--[^\n]*", "", match.group()).strip()
        if not re.match(r"(SELECT|WITH)\b", query, re.I) or "#" in query:
            continue
        if not re.search(r"\bsys\.", query):
            continue
        variables = sorted(set(re.findall(r"(?<!@)@\w+", query)))
        params = ", ".join(f"{v} INT" for v in variables) or None
        try:
            cursor.execute("EXEC sys.sp_describe_first_result_set @tsql = ?, @params = ?",
                           query, params).fetchall()
        except pyodbc.Error as exc:
            start = match.start() + len(match.group()) - len(match.group().lstrip())
            yield block.count("\n", 0, start), clean(exc)


def check_skills():
    """Skills follow the Agent Skills format and list every topic with its use_when text."""
    entry = re.compile(r"^- \[([^\]]+)\]\(references/([^)]+)\): (.+)$", re.M)
    problems = []
    for folder in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        name = re.search(r"^name: (.+)$", text, re.M)
        description = re.search(r'^description: "(.+)"$', text, re.M)
        if not name or name.group(1) != folder.name:
            problems.append(f"{folder.name}: name must match the folder")
        if not description or len(description.group(1)) > 1024:
            problems.append(f"{folder.name}: needs a quoted description of at most 1024 characters")
        listed = {target: use_when.strip() for _, target, use_when in entry.findall(text)}
        for path in sorted((folder / "references").glob("*.md")):
            use_when = re.search(r"^use_when: (.+)$", path.read_text(encoding="utf-8"), re.M)
            if path.name not in listed:
                problems.append(f"{folder.name}: {path.name} is not listed in SKILL.md")
            elif not use_when or use_when.group(1).strip() != listed[path.name]:
                problems.append(f"{folder.name}: text for {path.name} differs from its use_when")
    return problems


def clean(exc):
    return re.sub(r"\[[^\]]*\]", "", str(exc.args[-1])).split(" (SQL")[0].strip()


def check_sql(connection_string):
    import pyodbc

    connection = pyodbc.connect(connection_string, autocommit=True, timeout=10)
    connection.timeout = 10
    cursor = connection.cursor()
    major = int(cursor.execute(
        "SELECT CAST(SERVERPROPERTY('ProductMajorVersion') AS INT)").fetchone()[0])
    metadata = pyodbc.connect(connection_string, autocommit=True, timeout=10)
    metadata.timeout = 10
    cursor.execute("SET PARSEONLY ON")
    cursor.execute("SELECT 1")
    if cursor.description is not None:
        sys.exit("PARSEONLY is not active; refusing to send examples to the server")

    problems, checked, skipped = [], 0, 0
    for path in markdown_files():
        text = path.read_text(encoding="utf-8")
        name = path.relative_to(ROOT).as_posix()
        for match in FENCE.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            tags = match.group(1).split()
            unknown = [t for t in tags if t != "fragment" and t not in YEAR_TO_MAJOR]
            if unknown:
                problems.append(f"{name}:{line}: unknown fence tag {unknown[0]}")
                continue
            if "fragment" in tags or any(YEAR_TO_MAJOR.get(t, 0) > major for t in tags):
                skipped += 1
                continue
            if re.search("PARSEONLY", match.group(2), re.I):
                problems.append(f"{name}:{line}: tag as fragment, it mentions PARSEONLY")
                continue
            checked += 1
            for batch in GO.split(match.group(2)):
                error = parse_error(cursor, batch) if batch.strip() else None
                if error:
                    problems.append(f"{name}:{line}: {error}")
            for offset, error in system_query_errors(metadata.cursor(), match.group(2)):
                problems.append(f"{name}:{line + 1 + offset}: {error}")
    connection.close()
    metadata.close()
    print(f"SQL Server major version {major}: {checked} blocks parsed, {skipped} skipped")
    return problems


def main():
    parser = argparse.ArgumentParser(description="Check links and SQL examples")
    parser.add_argument("--links-only", action="store_true")
    parser.add_argument("--connection", default=os.environ.get("MSSQL_CONNECTION"))
    args = parser.parse_args()

    problems = check_links() + check_skills()
    if not args.links_only:
        if not args.connection:
            parser.error("give --connection, set MSSQL_CONNECTION, or use --links-only")
        problems += check_sql(args.connection)
    print("\n".join(problems))
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
