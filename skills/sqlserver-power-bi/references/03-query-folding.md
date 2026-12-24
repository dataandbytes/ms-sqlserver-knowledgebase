---
topic: Query folding from Power Query to SQL Server, native queries and how to confirm what is sent
keywords: [query folding, Power Query, M, Value.NativeQuery, EnableFolding, native query, View Native Query, Table.Buffer]
use_when: A Power BI refresh is slow or pulls whole tables, a Power Query step may not fold, or you are embedding a native SQL query.
---

# Query Folding

When steps fold, Power Query turns them into one SQL statement and SQL Server does the work. When a step does not fold, that step and usually everything after it run in the mashup engine, on rows already pulled across the network.

| Usually folds to SQL Server | Usually stops folding |
|---|---|
| Choose or remove columns, filter rows, rename | Add an index column |
| Merge or group within the same database | Merge with a file or another source |
| Sort, keep top rows, simple type changes | `Table.Buffer`, most custom M functions |

Connect to a view and keep the M short:

```powerquery
let
    Source   = Sql.Database("sql01", "SalesDW"),
    Sales    = Source{[Schema = "pbi", Item = "Sales"]}[Data],
    Filtered = Table.SelectRows(Sales, each [OrderDateTime] >= #datetime(2024, 1, 1, 0, 0, 0))
in
    Filtered
```

If you must write SQL, ask for folding explicitly, or later steps (including the incremental refresh filter) run locally:

```powerquery
let
    Source = Sql.Database("sql01", "SalesDW"),
    Sales  = Value.NativeQuery(
        Source,
        "SELECT OrderDateTime, CustomerKey, [Net Amount] FROM pbi.Sales",
        null,
        [EnableFolding = true])
in
    Sales
```

Folding wraps your SQL as a subquery, so it must be valid there:

```sql fragment
-- Both fail once wrapped as SELECT ... FROM ( <your query> ) AS t
WITH s AS (SELECT * FROM pbi.Sales) SELECT * FROM s        -- a CTE cannot start inside a subquery
SELECT * FROM pbi.Sales ORDER BY OrderDateTime             -- ORDER BY needs TOP or OFFSET there
```

**Confirm folding instead of assuming it:**
1. Right-click the last step. If **View Native Query** is available, it shows the SQL. If it is greyed out, folding may have stopped, though some connectors never show it.
2. Check on the server, which is the final word:

```sql
-- Recent statements that read the reporting views. High rows with no WHERE means folding stopped.
SELECT TOP (20) qs.last_execution_time, qs.execution_count, qs.last_rows,
       qs.last_elapsed_time / 1000 AS last_elapsed_ms, st.text
FROM sys.dm_exec_query_stats qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) st
WHERE st.text LIKE '%pbi%Sales%' AND st.text NOT LIKE '%dm_exec_query_stats%'
ORDER BY qs.last_execution_time DESC;
```

**Key rules:**
- Put filters and column removal first, and steps that do not fold last.
- Move heavy joins and business logic into a SQL view. It folds, it can be tuned, and it is under source control.
- DirectQuery tables need every step to fold. Import only gets slower without it.
