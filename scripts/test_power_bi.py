"""Run the Power BI topics end to end on a small star schema and check the results.

Every SQL block that is not tagged as a fragment is executed, in topic order,
inside one transaction that is always rolled back. Nothing is left behind.
Needs SQL Server 2019 or later for APPROX_COUNT_DISTINCT.

Usage: python scripts/test_power_bi.py --connection "<ODBC connection string>"
"""
import argparse
import os
import re
import sys
from pathlib import Path

import pyodbc

TOPICS = Path(__file__).resolve().parent.parent / "skills" / "sqlserver-power-bi" / "references"
FENCE = re.compile(r"^```sql\n(.*?)^```", re.M | re.S)
GO = re.compile(r"^[ \t]*GO[ \t]*$", re.I | re.M)

SAMPLE = """
INSERT INTO dw.DimCustomer (CustomerCode, CustomerName, Region)
VALUES ('C1', N'Contoso', N'North'), ('C2', N'Fabrikam', N'South');
INSERT INTO dw.DimProduct (ProductCode, ProductName, Category)
VALUES ('P1', N'Bike', N'Bikes'), ('P2', N'Helmet', N'Accessories');
WITH n AS (SELECT TOP (3000) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS i
           FROM sys.all_objects a CROSS JOIN sys.all_objects b)
INSERT INTO dw.StageSales
SELECT DATEADD(HOUR, i * 8, '2023-07-01'),
       CASE i % 3 WHEN 0 THEN 'C1' WHEN 1 THEN 'C2' ELSE 'late' END,  -- a third have no customer
       CASE i % 2 WHEN 0 THEN 'P1' ELSE 'P2' END, i % 5 + 1, i * 1.25, i
FROM n;
EXEC dw.LoadFactSales;
"""


def run(cursor, sql):
    """Execute a batch and return every result set, raising on any error."""
    results = []
    cursor.execute(sql)
    while True:
        if cursor.description:
            results.append(cursor.fetchall())
        if not cursor.nextset():
            return results


def main():
    parser = argparse.ArgumentParser(description="Run the Power BI SQL end to end")
    parser.add_argument("--connection", default=os.environ.get("MSSQL_CONNECTION"))
    args = parser.parse_args()
    if not args.connection:
        parser.error("give --connection or set MSSQL_CONNECTION")

    connection = pyodbc.connect(args.connection, autocommit=False, timeout=10)
    connection.timeout = 30
    cursor = connection.cursor()
    results, blocks, failures = {}, 0, []

    def check(label, actual, expected):
        print(f"{'ok  ' if actual == expected else 'FAIL'} {label}: {actual}")
        if actual != expected:
            failures.append(label)

    def scalar(sql):
        return run(cursor, sql)[0][0][0]

    try:
        for path in sorted(TOPICS.glob("*.md")):
            results[path.name[:2]] = []
            for block in FENCE.findall(path.read_text(encoding="utf-8")):
                blocks += 1
                for batch in filter(str.strip, GO.split(block)):
                    try:
                        results[path.name[:2]] += run(cursor, batch)
                    except pyodbc.Error as exc:
                        sys.exit(f"FAIL {path.name}: {exc.args[-1]}\n{batch.strip()[:300]}")
            if path.name.startswith("02"):
                run(cursor, SAMPLE)
            if path.name.startswith("05"):
                check("indexed view total equals fact total", scalar(
                      "SELECT CASE WHEN (SELECT SUM([Net Amount]) FROM pbi.[Sales Daily]) = "
                      "(SELECT SUM(NetAmount) FROM dw.FactSales) THEN 1 ELSE 0 END"), 1)
                # Topic 07 explains why: a security policy cannot share a table with an indexed view
                run(cursor, "DROP VIEW pbi.[Sales Daily]; DROP VIEW dw.SalesDaily")
        print(f"{blocks} blocks executed")

        check("date rows, 2022 to 2027", scalar("SELECT COUNT(*) FROM dw.DimDate"), 2191)
        check("date gaps", len(results["01"][-1]), 0)
        check("fiscal year and quarter of 2024-07-01", tuple(run(cursor,
              "SELECT FiscalYear, FiscalQuarter FROM dw.DimDate WHERE DateKey = 20240701")[0][0]), (2025, 1))
        check("fiscal year and quarter of 2024-06-30", tuple(run(cursor,
              "SELECT FiscalYear, FiscalQuarter FROM dw.DimDate WHERE DateKey = 20240630")[0][0]), (2024, 4))
        check("weekend days in the first week of 2024", scalar(
              "SELECT COUNT(*) FROM dw.DimDate WHERE IsWeekend = 1 AND DateKey BETWEEN 20240101 AND 20240107"), 2)
        check("months with more than one sort value", scalar(
              "SELECT COUNT(*) FROM (SELECT MonthLabel FROM dw.DimDate GROUP BY MonthLabel "
              "HAVING COUNT(DISTINCT MonthSort) > 1) x"), 0)
        check("facts loaded", scalar("SELECT COUNT(*) FROM dw.FactSales"), 3000)
        check("facts on the unknown customer", scalar(
              "SELECT COUNT(*) FROM dw.FactSales WHERE CustomerKey = 0"), 1000)
        check("untrusted or nullable fact keys", sum(
              1 for r in results["05"][0] if r.is_nullable or r.is_disabled or r.is_not_trusted), 0)
        check("aggregation mismatches", len(results["06"][-1]), 0)
        check("wrong and right margin", [round(float(v), 2) for v in results["08"][0][0]], [0.5, 0.11])
        check("duplicate and orphan keys", [len(results["10"][0]), len(results["10"][1])], [0, 0])

        run(cursor, "UPDATE dw.FactSales SET ModifiedAt = '2020-01-01'")
        run(cursor, "UPDATE dw.FactSales SET Quantity = 9 WHERE SalesKey = "
                    "(SELECT MIN(SalesKey) FROM dw.FactSales)")
        check("rows stamped by the change trigger", scalar(
              "SELECT COUNT(*) FROM dw.FactSales WHERE ModifiedAt > '2021-01-01'"), 1)

        run(cursor, "INSERT INTO dw.UserRegion VALUES (N'a@example.com', SUSER_SNAME(), N'North')")
        run(cursor, "ALTER SECURITY POLICY dw.SalesAccess WITH (STATE = ON)")
        check("rows visible with the security policy on", scalar("SELECT COUNT(*) FROM pbi.Sales"), 1000)
    finally:
        connection.rollback()
        connection.close()
    print(f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
