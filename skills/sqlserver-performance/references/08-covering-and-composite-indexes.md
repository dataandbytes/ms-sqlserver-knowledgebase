---
topic: Covering indexes, INCLUDE columns, and composite key ordering
keywords: [covering index, INCLUDE, key lookup, composite key, column order, equality range order by]
use_when: A query has a Key Lookup, or you are deciding column order for a multi-column index.
---

# Covering Indexes + Composite Key Ordering

A covering index satisfies a query entirely from the index — no Key Lookup back to the clustered index. Each Key Lookup traverses the clustered B-tree (2–4 page reads) per row; at 1,000 rows that is thousands of extra logical reads, scaling linearly.

**Rule:** put a column in the index *key* only if it appears in WHERE / JOIN / ORDER BY. Everything else goes in INCLUDE.

```sql
-- Before: Key Lookup for OrderDate, Status, TotalAmt
CREATE NONCLUSTERED INDEX IX_Orders_CustomerID ON dbo.Orders (CustomerID);
-- After: covering, no Key Lookup
CREATE NONCLUSTERED INDEX IX_Orders_CustomerID_Covering
    ON dbo.Orders (CustomerID) INCLUDE (OrderDate, Status, TotalAmt);
```

**INCLUDE limits:** a nonclustered key can hold 32 columns and 1,700 bytes (900 bytes for a clustered key, and for every key before SQL Server 2016). INCLUDE columns are leaf-only, don't count toward those limits, and can be almost any type, including `NVARCHAR(MAX)`.

**Composite key ordering:** equality predicates first, range predicates last, ORDER BY columns after equality columns (free sort). A range column in the middle of the key blocks seeks on all subsequent columns.

```sql
-- WHERE CustomerID = @cid AND Status = @status AND OrderDate > @since
CREATE NONCLUSTERED INDEX IX_Orders_Customer_Status_Date
    ON dbo.Orders (CustomerID, Status, OrderDate) INCLUDE (TotalAmt);
```

Detect Key Lookups in the plan cache:

```sql
SELECT TOP 20 qs.total_logical_reads / qs.execution_count AS avg_reads, qs.execution_count,
       SUBSTRING(st.text, (qs.statement_start_offset/2)+1, 200) AS stmt
FROM sys.dm_exec_query_stats qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) st
CROSS APPLY sys.dm_exec_query_plan(qs.plan_handle) qp
WHERE CAST(qp.query_plan AS NVARCHAR(MAX)) LIKE '%Lookup="1"%'   -- how plan XML marks a Key or RID Lookup
ORDER BY avg_reads DESC;
```
