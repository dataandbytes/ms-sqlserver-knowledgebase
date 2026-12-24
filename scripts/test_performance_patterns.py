"""Run key performance and administration examples from the topic files.

Each check takes the example out of its topic, runs it, and looks at the effect:
nothing lost while archiving, no table lock, the partition really switched.
Changes are rolled back; the locking check uses its own throwaway database.

Usage: python scripts/test_performance_patterns.py --connection "<ODBC connection string>"
"""
import argparse
import os
import re
import sys
import uuid
from pathlib import Path

import pyodbc

SKILLS = Path(__file__).resolve().parent.parent / "skills"
PERFORMANCE = SKILLS / "sqlserver-performance" / "references"
FENCE = re.compile(r"^```sql\n(.*?)^```", re.M | re.S)
ROWS = "(SELECT TOP (%d) ROW_NUMBER() OVER (ORDER BY (SELECT 1)) AS n FROM sys.all_objects a CROSS JOIN sys.all_objects b) x"


def example(topic, contains):
    for block in FENCE.findall((PERFORMANCE / topic).read_text(encoding="utf-8")):
        if contains in block:
            return block
    sys.exit(f"{topic}: no example that contains {contains!r}")


def run(cur, sql):
    """Run a batch and return the rows of its last result set."""
    cur.execute(sql)
    rows = []
    while True:
        if cur.description:
            rows = cur.fetchall()
        if not cur.nextset():
            return rows


def archive_loses_nothing(cur):
    # The date index makes "TOP without ORDER BY" pick different rows than a scan would
    run(cur, f"""CREATE TABLE dbo.Orders (OrderID INT PRIMARY KEY NONCLUSTERED, CustomerID INT, TotalAmt INT, OrderDate DATETIME2, Pad CHAR(200));
                 INSERT dbo.Orders SELECT n, n, 1, DATEADD(MINUTE, -n, '20150101'), '' FROM {ROWS % 9000};
                 INSERT dbo.Orders VALUES (9001, 1, 1, SYSDATETIME(), '');
                 CREATE INDEX IX_Date ON dbo.Orders (OrderDate) INCLUDE (OrderID);
                 CREATE TABLE dbo.OrderArchive (OrderID INT, CustomerID INT, TotalAmt INT, OrderDate DATETIME2)""")
    run(cur, example("22-chunked-dml.md", "dbo.OrderArchive"))
    counts = run(cur, "SELECT (SELECT COUNT(*) FROM dbo.Orders), (SELECT COUNT(DISTINCT OrderID) FROM dbo.OrderArchive)")[0]
    return tuple(counts), (1, 9000)


def chunk_keeps_row_locks(connection_string):
    # Needs committed rows in a real table: a temp table, or rows inserted by the
    # same open transaction, would hide an escalation. So it uses a throwaway database.
    connection = pyodbc.connect(connection_string, autocommit=True)
    own = connection.cursor()
    database = "zz_docs_" + uuid.uuid4().hex[:12]
    own.execute(f"CREATE DATABASE {database}")
    try:
        own.execute(f"USE {database}")
        run(own, f"""CREATE TABLE dbo.AuditLog (ID INT PRIMARY KEY, LoggedAt DATETIME2, A INT, INDEX IX_A (A));
                     INSERT dbo.AuditLog SELECT n, '20200101', n FROM {ROWS % 12000}""")
        run(own, example("22-chunked-dml.md", "FROM dbo.AuditLog"))
        row = run(own, """SELECT (SELECT COUNT(*) FROM dbo.AuditLog), SUM(index_lock_promotion_count)
                          FROM sys.dm_db_index_operational_stats(DB_ID(), OBJECT_ID('dbo.AuditLog'), NULL, NULL)""")[0]
        return tuple(row), (0, 0)
    finally:
        own.execute("USE master")
        own.execute(f"ALTER DATABASE {database} SET SINGLE_USER WITH ROLLBACK IMMEDIATE")
        own.execute(f"DROP DATABASE {database}")
        connection.close()


def partition_switches(cur):
    run(cur, "DROP TABLE dbo.Orders")
    run(cur, """CREATE PARTITION FUNCTION pfTest (DATETIME2) AS RANGE RIGHT FOR VALUES ('20240101');
                CREATE PARTITION SCHEME psTest AS PARTITION pfTest ALL TO ([PRIMARY]);
                CREATE TABLE dbo.Orders (OrderID INT NOT NULL, CustomerID INT NOT NULL, OrderDate DATETIME2 NOT NULL,
                    TotalAmt DECIMAL(12,2) NOT NULL, PRIMARY KEY CLUSTERED (OrderID, OrderDate)) ON psTest (OrderDate);
                INSERT dbo.Orders VALUES (1, 1, '20230601', 5), (2, 1, '20240601', 5)""")
    block = example("24-partition-switching-and-log-management.md", "SWITCH PARTITION")
    rows = run(cur, block.split("TRUNCATE TABLE")[0] + "\nSELECT (SELECT COUNT(*) FROM dbo.Orders), (SELECT COUNT(*) FROM dbo.OrdersArchive_2023)")
    return tuple(rows[0]), (1, 1)


def sargable_date_rewrite_matches(cur):
    text = (PERFORMANCE / "25-sargability.md").read_text(encoding="utf-8")
    old, new = re.search(r"\| `WHERE (DATEDIFF\(day, col.*?)` \| `WHERE (.*?)`", text).groups()
    different = run(cur, f"""SELECT COUNT(*) FROM (SELECT DATEADD(HOUR, -n, GETDATE()) AS col FROM {ROWS % 1000}) d
                             WHERE CASE WHEN {old} THEN 1 ELSE 0 END <> CASE WHEN {new} THEN 1 ELSE 0 END""")
    return different[0][0], 0


def staleness_report_survives_big_changes(cur):
    run(cur, "DROP TABLE dbo.Orders")
    run(cur, f"""CREATE TABLE dbo.Orders (ID INT PRIMARY KEY, V INT, INDEX IX_V (V));
                 INSERT dbo.Orders VALUES (1, 1); UPDATE STATISTICS dbo.Orders WITH FULLSCAN;
                 INSERT dbo.Orders SELECT n + 1, n FROM {ROWS % 500}""")
    rows = run(cur, example("14-stats-auto-update-thresholds.md", "pct_modified").split("-- Freshness")[0])
    return max(r.pct_modified for r in rows) > 999, True


CASES = [
    # First: later checks hold system table locks that this one would wait for
    ("a delete chunk never locks the whole table", chunk_keeps_row_locks),
    ("archiving copies every deleted row", archive_loses_nothing),
    ("the partition switches into the archive table", partition_switches),
    ("the seekable date filter returns the same rows", sargable_date_rewrite_matches),
    ("the staleness report handles more than 999% changes", staleness_report_survives_big_changes),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--connection", default=os.environ.get("MSSQL_CONNECTION"))
    args = parser.parse_args()
    if not args.connection:
        sys.exit("Set MSSQL_CONNECTION or pass --connection")
    connection = pyodbc.connect(args.connection, autocommit=False)
    cur = connection.cursor()
    failures = 0
    try:
        for name, check in CASES:
            got, expected = check(args.connection if check is chunk_keeps_row_locks else cur)
            ok = got == expected
            failures += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f": expected {expected}, got {got}"))
    finally:
        connection.rollback()
        connection.close()
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
