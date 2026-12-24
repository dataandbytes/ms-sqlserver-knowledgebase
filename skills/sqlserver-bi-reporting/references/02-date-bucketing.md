---
topic: Date bucketing — DATETRUNC, DATE_BUCKET, DATEADD/DATEDIFF patterns, SARGable date filters
keywords: [date bucketing, DATETRUNC, DATE_BUCKET, DATEADD, DATEDIFF, SARGable, date filter, time bucket, 15-minute bucket, week start]
use_when: Truncating dates to a period boundary, grouping into fixed-width time buckets, or writing SARGable date range filters.
---

# Date Bucketing

```sql
-- DATETRUNC (SQL Server 2022+): clean truncation to any part
SELECT DATETRUNC(month,  OrderDate) AS MonthStart  FROM Sales.Orders;
SELECT DATETRUNC(iso_week, EventTime) AS WeekStart FROM Logs.Events;   -- Monday; plain week depends on DATEFIRST
SELECT DATETRUNC(quarter,SaleDate)  AS QtrStart    FROM Sales.Summary;

-- DATE_BUCKET (SQL Server 2022+): arbitrary interval bucketing
SELECT DATE_BUCKET(minute, 15, ReadingTime) AS Bucket15Min
FROM Sensors.Readings;   -- rounds down to nearest 15-min boundary

-- Pre-2022: DATEADD/DATEDIFF pattern
-- Month start
SELECT DATEADD(month, DATEDIFF(month, 0, OrderDate), 0) AS MonthStart FROM Sales.Orders;
-- Week start (Monday). DATEDIFF(week) always counts Sundays, so it would put a Sunday in the following week.
SELECT DATEADD(day, DATEDIFF(day, 0, OrderDate) / 7 * 7, 0) AS WeekStart FROM Sales.Orders;
-- Quarter start
SELECT DATEADD(quarter, DATEDIFF(quarter, 0, OrderDate), 0) AS QtrStart FROM Sales.Orders;

-- SARGable date filters (use range predicates, never wrap the column in a function)
-- WRONG: WHERE YEAR(OrderDate) = 2024 AND MONTH(OrderDate) = 3
-- RIGHT:
SELECT OrderID FROM Sales.Orders
WHERE OrderDate >= '2024-03-01' AND OrderDate < '2024-04-01';
-- AVOID: WHERE CONVERT(DATE, OrderDate) = '2024-03-15'
-- RIGHT:
SELECT OrderID FROM Sales.Orders
WHERE OrderDate >= '2024-03-15' AND OrderDate < '2024-03-16';
```

**Key rules:**
- A function on the column side of a WHERE predicate (`YEAR(col)`, `DATEADD(..., col)`) makes it non-SARGable: the optimizer cannot seek on the index. `CAST(col AS DATE)` is an exception that can still seek, but a range predicate gives better row estimates.
- `DATEDIFF` counts boundaries crossed, not elapsed time. `DATEDIFF(year, '2023-12-31', '2024-01-01')` is 1. To test elapsed time, compare with `DATEADD`: `EndTime > DATEADD(minute, 30, StartTime)`.
- `DATETRUNC` and `DATE_BUCKET` are for SELECT lists and GROUP BY, not WHERE — use range predicates in WHERE.
- `DATEDIFF(month, 0, date)` counts months since 1900-01-01, then `DATEADD` adds that count back — the result is always midnight on the first of the month, regardless of time component.
