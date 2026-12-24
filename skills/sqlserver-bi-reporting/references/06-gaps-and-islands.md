---
topic: Gaps and islands — ROW_NUMBER difference technique, streaks, session analysis
keywords: [gaps and islands, ROW_NUMBER, difference technique, consecutive, streak, session, island, gap, LEAD, status change]
use_when: Finding consecutive sequences, identifying gaps in a series, detecting session boundaries, or tracking status change streaks.
---

# Gaps and Islands

## The ROW_NUMBER Difference Technique

Subtract the row number from the date. Within a run of consecutive periods the result is constant, and any gap changes it. Remove duplicate periods first, or they break the run:

```sql
-- Customer purchase streaks (consecutive months with purchases)
WITH MonthlyPurchases AS (
    SELECT CustomerID,
           DATETRUNC(month, OrderDate) AS PurchaseMonth
    FROM Sales.Orders
    GROUP BY CustomerID, DATETRUNC(month, OrderDate)
),
Numbered AS (
    SELECT CustomerID, PurchaseMonth,
           DATEADD(month, -ROW_NUMBER() OVER (PARTITION BY CustomerID ORDER BY PurchaseMonth),
                   PurchaseMonth) AS IslandKey   -- same value for consecutive months
    FROM MonthlyPurchases
)
SELECT CustomerID,
       MIN(PurchaseMonth) AS StreakStart,
       MAX(PurchaseMonth) AS StreakEnd,
       COUNT(*) AS StreakLength
FROM Numbered
GROUP BY CustomerID, IslandKey
HAVING COUNT(*) >= 3  -- streaks of 3+ months only
ORDER BY CustomerID, StreakStart;
```

## Gap Detection with LEAD

```sql
-- Find gaps in order sequence within customer
SELECT CustomerID, OrderNo,
       LEAD(OrderNo) OVER (PARTITION BY CustomerID ORDER BY OrderNo) AS NextOrderNo,
       LEAD(OrderNo) OVER (PARTITION BY CustomerID ORDER BY OrderNo) - OrderNo - 1 AS GapSize
FROM Sales.[Order]
-- Window functions cannot appear in WHERE — wrap in CTE:
```

```sql
WITH Gaps AS (
    SELECT CustomerID, OrderNo,
           LEAD(OrderNo) OVER (PARTITION BY CustomerID ORDER BY OrderNo) - OrderNo - 1 AS GapSize
    FROM Sales.[Order]
)
SELECT * FROM Gaps WHERE GapSize > 0;
```

## Session Analysis (30-minute timeout)

```sql
WITH Events AS (
    SELECT UserID, EventTime,
           LAG(EventTime) OVER (PARTITION BY UserID ORDER BY EventTime) AS PrevEventTime
    FROM WebLogs.Events
),
Sessions AS (
    SELECT UserID, EventTime,
           SUM(CASE WHEN EventTime > DATEADD(minute, 30, PrevEventTime)
                    OR PrevEventTime IS NULL THEN 1 ELSE 0 END)
               OVER (PARTITION BY UserID ORDER BY EventTime ROWS UNBOUNDED PRECEDING) AS SessionNo
    FROM Events
)
SELECT UserID, SessionNo,
       MIN(EventTime) AS SessionStart,
       MAX(EventTime) AS SessionEnd,
       COUNT(*) AS EventCount
FROM Sessions
GROUP BY UserID, SessionNo;
```

**Key rules:**
- Do not test a timeout with `DATEDIFF(minute, a, b) > 30`. It counts minute boundaries, so 10:00:00 to 10:30:59 gives 30 and the new session is missed. Compare with `DATEADD(minute, 30, a)`.
- A global `ROW_NUMBER` minus a per-customer one does not find date gaps. That form finds runs of the same status in ordered rows.
- To count sessions only, sum the new-session flag per user. No second window is needed.
