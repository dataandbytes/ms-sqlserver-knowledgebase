---
topic: Incremental refresh against SQL Server, with RangeStart and RangeEnd, supporting indexes and change detection
keywords: [incremental refresh, RangeStart, RangeEnd, partition, detect data changes, ModifiedAt, hybrid table, integer date key, refresh policy]
use_when: Setting up or troubleshooting Power BI incremental refresh on a SQL Server fact table, or indexing the source for it.
---

# Incremental Refresh

Power BI replaces the `RangeStart` and `RangeEnd` parameters for each partition and refreshes only recent ones. The filter must fold, or each partition can read the whole table.

```powerquery
// RangeStart and RangeEnd: exact names, type Date/Time
let
    Source   = Sql.Database("sql01", "SalesDW"),
    Sales    = Source{[Schema = "pbi", Item = "Sales"]}[Data],
    Filtered = Table.SelectRows(Sales, each [OrderDateTime] >= RangeStart and [OrderDateTime] < RangeEnd)
in
    Filtered
```

Use `>=` on one side and `<` on the other. With `<=` on both, a row exactly on a boundary loads into two partitions and is counted twice.

If the table has only an integer date key, convert the parameters, never the column:

```powerquery
let
    DateKey  = (x as datetime) => Date.Year(x) * 10000 + Date.Month(x) * 100 + Date.Day(x),
    Source   = Sql.Database("sql01", "SalesDW"),
    Sales    = Source{[Schema = "pbi", Item = "Sales"]}[Data],
    Filtered = Table.SelectRows(Sales, each [OrderDateKey] >= DateKey(RangeStart) and [OrderDateKey] < DateKey(RangeEnd))
in
    Filtered
```

Each partition becomes a date range query, so index for that:

```sql
CREATE INDEX IX_FactSales_OrderDateTime
    ON dw.FactSales (OrderDateTime)
    INCLUDE (OrderDateKey, CustomerKey, ProductKey, Quantity, NetAmount, CostAmount, ModifiedAt);
GO

-- The shape of the query each partition sends. It should be an index seek.
DECLARE @RangeStart DATETIME2 = '2024-03-01', @RangeEnd DATETIME2 = '2024-04-01';
SELECT OrderDateKey, CustomerKey, ProductKey, OrderDateTime, Quantity, [Net Amount], [Cost Amount], ModifiedAt
FROM pbi.Sales
WHERE OrderDateTime >= @RangeStart AND OrderDateTime < @RangeEnd;
GO
```

**Detect data changes** skips a partition when the maximum of a column has not moved. That column must change on every update, so maintain it in the database:

```sql
CREATE INDEX IX_FactSales_ModifiedAt ON dw.FactSales (OrderDateTime, ModifiedAt);
GO
CREATE TRIGGER dw.trg_FactSales_Modified ON dw.FactSales AFTER UPDATE AS
BEGIN
    SET NOCOUNT ON;
    IF UPDATE(ModifiedAt) RETURN;   -- also stops the trigger acting on its own update
    UPDATE f SET ModifiedAt = SYSUTCDATETIME()
    FROM dw.FactSales f JOIN inserted i ON i.SalesKey = f.SalesKey;
END;
GO
```

**Key rules:**
- The partition column must not change. If an order date moves to another period, the old partition keeps its copy until it is refreshed.
- Use a different column for change detection than for partitioning.
- Deleted rows are not detected. Use a soft-delete flag, or refresh the affected partitions.
- Set the refresh window to cover how late data really arrives. Rows older than the window are not picked up.
- Incremental refresh works on Pro. The real-time DirectQuery partition needs Premium, Premium Per User or Embedded.
- The first refresh in the service loads all history. Plan for the time limit: two hours on Pro, five on Premium.
