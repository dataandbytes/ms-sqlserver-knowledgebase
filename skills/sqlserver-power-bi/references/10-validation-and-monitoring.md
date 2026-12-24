---
topic: Reconciling a Power BI model with SQL Server and monitoring the queries it sends
keywords: [validation, reconciliation, wrong totals, monitoring, Query Store, refresh failure, orphan keys, duplicate keys, program_name]
use_when: Power BI totals do not match SQL Server, a relationship or refresh fails, or you need to see what Power BI is running on the server.
---

# Validation and Monitoring

Run these after each load, before the Power BI refresh. Both must return no rows:

```sql
-- Duplicate keys on the "one" side: the relationship cannot be created, or the refresh fails
SELECT CustomerKey, COUNT(*) AS copies FROM pbi.Customer GROUP BY CustomerKey HAVING COUNT(*) > 1;

-- Fact keys with no dimension row: they appear as a blank member in visuals
SELECT s.CustomerKey, COUNT(*) AS fact_rows
FROM pbi.Sales s
WHERE NOT EXISTS (SELECT 1 FROM pbi.Customer c WHERE c.CustomerKey = s.CustomerKey)
GROUP BY s.CustomerKey;
```

Totals to compare with a plain table visual that has the same columns:

```sql
SELECT d.[Year], d.MonthSort, COUNT_BIG(*) AS sales_rows, SUM(s.[Net Amount]) AS net_amount
FROM pbi.Sales s
JOIN pbi.[Date] d ON d.DateKey = s.OrderDateKey
GROUP BY d.[Year], d.MonthSort
ORDER BY d.MonthSort;
```

| Symptom | Likely cause |
|---|---|
| Power BI total is higher | `<=` on both incremental refresh boundaries, or a many-to-many relationship |
| Power BI total is lower | **Assume referential integrity** set with missing keys, RLS on the refresh account, or stale data |
| Rows under a blank member | Fact keys missing from the dimension |
| Correct by month, wrong in total | An averaged ratio or a summed distinct count |

See what is running now:

```sql
SELECT s.session_id, s.login_name, s.host_name, s.program_name,
       r.status, r.wait_type, r.blocking_session_id, r.total_elapsed_time / 1000 AS elapsed_s, t.text
FROM sys.dm_exec_requests r
JOIN sys.dm_exec_sessions s ON s.session_id = r.session_id
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) t
WHERE s.is_user_process = 1 AND s.session_id <> @@SPID
ORDER BY r.total_elapsed_time DESC;
```

And over time, from Query Store:

```sql
SELECT TOP (20) q.query_id, SUM(rs.count_executions) AS executions,
       SUM(rs.avg_duration * rs.count_executions) / SUM(rs.count_executions) / 1000 AS avg_ms,
       MAX(rs.max_rowcount) AS max_rows, MIN(qt.query_sql_text) AS sample_sql
FROM sys.query_store_query_text qt
JOIN sys.query_store_query q          ON q.query_text_id = qt.query_text_id
JOIN sys.query_store_plan p           ON p.query_id = q.query_id
JOIN sys.query_store_runtime_stats rs ON rs.plan_id = p.plan_id
WHERE qt.query_sql_text LIKE '%pbi%'
GROUP BY q.query_id
ORDER BY SUM(rs.avg_duration * rs.count_executions) DESC;
```

**Key rules:**
- Give Power BI its own login. Its load is then easy to separate, limit and audit.
- A refresh reads tables at slightly different times. Finish the load before the refresh starts, or facts can arrive without their dimension rows.
- Trace from the visual with Performance Analyzer in Desktop: copy the query, then run it in DAX Studio to see the SQL it produces.
