"""Run key reporting examples straight from the topic files and check their results.

Parsing cannot find SQL that runs and returns the wrong answer. Each case here
takes a block from a topic, runs it on small tables that contain the awkward
data (ties, gaps, Sundays, timeouts with seconds), and compares the rows.
Everything runs in one transaction that is rolled back.

Usage: python scripts/test_query_patterns.py --connection "<ODBC connection string>"
"""
import argparse
import os
import re
import sys
from pathlib import Path

import pyodbc

TOPICS = Path(__file__).resolve().parent.parent / "skills" / "sqlserver-bi-reporting" / "references"
FENCE = re.compile(r"^```sql\n(.*?)^```", re.M | re.S)

SETUP = [
    "CREATE SCHEMA Sales", "CREATE SCHEMA WebLogs",
    """CREATE TABLE Sales.Orders (OrderID INT PRIMARY KEY, CustomerID INT, OrderDate DATETIME, TotalAmount INT);
       INSERT INTO Sales.Orders VALUES (1, 1, '20240105', 5), (2, 1, '20240120', 5), (3, 1, '20240205', 5),
           (4, 1, '20240405', 5), (5, 1, '20240505', 5), (6, 1, '20240605', 5), (7, 2, '20240310 09:00', 7), (8, 2, '20240310 09:00', 3)""",
    """CREATE TABLE Sales.OrderLines (ProductID INT, Qty INT, UnitPrice DECIMAL(10,2));
       INSERT INTO Sales.OrderLines VALUES (1, 1, 90), (2, 1, 6), (3, 1, 4)""",
    """CREATE TABLE WebLogs.Events (UserID INT, EventTime DATETIME2(0));
       INSERT INTO WebLogs.Events VALUES (1, '2024-01-01 10:00:00'), (1, '2024-01-01 10:30:00'), (1, '2024-01-01 11:00:30')""",
    """CREATE TABLE dbo.Calendar (DateKey DATE PRIMARY KEY);
       INSERT INTO dbo.Calendar VALUES ('20240309'), ('20240310')""",
]


def example(topic, start, end=";"):
    """Return the statement in a topic that begins with `start`."""
    for block in FENCE.findall((TOPICS / topic).read_text(encoding="utf-8")):
        if start in block:
            return block[block.index(start):].split(end)[0]
    sys.exit(f"{topic}: no example that starts with {start!r}")


CASES = [
    ("streaks stop at a missing month", "06-gaps-and-islands.md", "WITH MonthlyPurchases", "",
     lambda r: [(x.CustomerID, str(x.StreakStart)[:7], x.StreakLength) for x in r], [(1, "2024-04", 3)]),
    ("a session ends after 30 minutes and 30 seconds", "06-gaps-and-islands.md", "WITH Events AS", "",
     lambda r: sorted(x.EventCount for x in r), [1, 2]),
    ("a Sunday belongs to the week before", "02-date-bucketing.md", "SELECT DATEADD(day, DATEDIFF(day, 0, OrderDate) / 7", "",
     lambda r: sorted({str(x.WeekStart)[:10] for x in r if "2024-03" in str(x.WeekStart)}), ["2024-03-04"]),
    ("gap filling keeps the last day", "04-calendar-table.md", "SELECT c.DateKey, ISNULL(",
     "DECLARE @Start DATE = '20240309', @End DATE = '20240310'; ",
     lambda r: [x.Revenue for x in r], [0, 10]),
    ("tied orders add one at a time", "01-window-functions.md", "SELECT OrderDate, TotalAmount,", "",
     lambda r: sorted(x.RunningTotal for x in r), [5, 10, 15, 22, 25, 30, 35, 40]),
    ("a product with 90% of revenue is class A", "09-real-world-scenarios.md", "WITH ProductRevenue", "",
     lambda r: [x.ABC_Class for x in r], ["A", "B", "C"]),
]


def main():
    parser = argparse.ArgumentParser(description="Check the results of key examples")
    parser.add_argument("--connection", default=os.environ.get("MSSQL_CONNECTION"))
    args = parser.parse_args()
    if not args.connection:
        parser.error("give --connection or set MSSQL_CONNECTION")
    connection = pyodbc.connect(args.connection, autocommit=False, timeout=10)
    connection.timeout = 30
    cursor, failures = connection.cursor(), 0
    try:
        for statement in SETUP:
            cursor.execute(statement)
            while cursor.nextset():
                pass
        for label, topic, start, prefix, read, expected in CASES:
            actual = read(cursor.execute(prefix + example(topic, start)).fetchall())
            failures += actual != expected
            print(f"{'ok  ' if actual == expected else 'FAIL'} {label}: {actual}")
    finally:
        connection.rollback()
        connection.close()
    print(f"{failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
