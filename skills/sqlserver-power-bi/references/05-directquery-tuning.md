---
topic: Tuning SQL Server for Power BI DirectQuery, with referential integrity, columnstore, indexed views and RCSI
keywords: [DirectQuery, performance, assume referential integrity, INNER JOIN, trusted foreign key, columnstore, indexed view, NOEXPAND, RCSI, one million rows]
use_when: DirectQuery visuals are slow, time out or fail with a row limit, or you are preparing a SQL Server source for DirectQuery.
---

# Tuning for DirectQuery

Each visual sends at least one query, and every slicer click sends them again. Tune for many short aggregate queries.

**1. Turn outer joins into inner joins.** Power BI joins with `LEFT OUTER JOIN` unless the relationship has **Assume referential integrity** set. Set it only when it is true, because otherwise rows without a match vanish from totals.

```sql
-- Safe to assume only if the key is NOT NULL and the foreign key is enabled and trusted
SELECT fk.name, OBJECT_NAME(fk.parent_object_id) AS table_name, c.name AS column_name,
       c.is_nullable, fk.is_disabled, fk.is_not_trusted
FROM sys.foreign_keys fk
JOIN sys.foreign_key_columns fkc ON fkc.constraint_object_id = fk.object_id
JOIN sys.columns c ON c.object_id = fkc.parent_object_id AND c.column_id = fkc.parent_column_id
WHERE fk.parent_object_id = OBJECT_ID('dw.FactSales');

-- Make a constraint trusted again after a load that disabled it
ALTER TABLE dw.FactSales WITH CHECK CHECK CONSTRAINT FK_FactSales_Customer;
```

**2. Store the fact for scans.** A columnstore index suits the "sum by month and region" queries that visuals send:

```sql
CREATE NONCLUSTERED COLUMNSTORE INDEX NCCI_FactSales
    ON dw.FactSales (OrderDateKey, CustomerKey, ProductKey, Quantity, NetAmount, CostAmount);
```

**3. Pre-aggregate the common summaries.** Power BI writes the SQL, so you cannot add hints to it. Put `NOEXPAND` in a wrapper view, which also makes the indexed view usable outside Enterprise edition:

```sql
CREATE VIEW dw.SalesDaily WITH SCHEMABINDING AS
SELECT OrderDateKey, ProductKey,
       SUM(NetAmount) AS NetAmount, SUM(Quantity) AS Quantity,
       COUNT_BIG(*) AS RowCnt               -- required in an indexed view with GROUP BY
FROM dw.FactSales
GROUP BY OrderDateKey, ProductKey;
GO
CREATE UNIQUE CLUSTERED INDEX IX_SalesDaily ON dw.SalesDaily (OrderDateKey, ProductKey);
GO
CREATE VIEW pbi.[Sales Daily] AS
SELECT OrderDateKey, ProductKey, NetAmount AS [Net Amount], Quantity, RowCnt
FROM dw.SalesDaily WITH (NOEXPAND);
GO
```

**4. Stop loads from blocking reports.** With read committed snapshot isolation, readers see the last committed version instead of waiting:

```sql fragment
-- Changes behaviour for the whole database and needs tempdb space: test first
ALTER DATABASE SalesDW SET READ_COMMITTED_SNAPSHOT ON WITH ROLLBACK IMMEDIATE;
```

**Limits to design around:**

| Limit | What to do |
|---|---|
| 1,000,000 rows in an intermediate result | Filter earlier, group in SQL, avoid visuals at transaction grain |
| About 4 minutes per query in the service | Tune or pre-aggregate; a longer timeout does not help |
| 10 connections per source by default | Fewer visuals per page; raise the limit only if the server can take it |

**Key rules:**
- Relate tables on indexed integer columns. A calculated column in a relationship puts its expression in every join and usually prevents index use.
- Give reports a page of summaries and drill through to detail, rather than one page with everything.
- Add an Apply button to slicers so each change does not requery the page.
- An indexed view is maintained on every write. Check load times after adding one.
- An indexed view and a SQL Server security policy cannot share a table (error 33265). If the database must enforce row-level security, use the columnstore index or a summary table instead.
