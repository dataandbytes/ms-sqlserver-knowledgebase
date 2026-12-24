---
topic: User-defined aggregations over a DirectQuery fact, with the SQL Server aggregation table behind them
keywords: [aggregations, aggregation table, composite model, DirectQuery detail, Import, Dual, manage aggregations, GroupBy, precedence]
use_when: A DirectQuery fact is too slow for summary visuals but too large to import, and you want Power BI to use a small imported summary automatically.
---

# Aggregation Tables

Power BI answers from a small imported summary when it can, and goes to SQL Server only for detail.

```sql
-- Types must match the detail columns, so cast the sums back; SUM widens a decimal to DECIMAL(38,4)
CREATE TABLE dw.AggSales (
    OrderDateKey INT           NOT NULL,
    ProductKey   INT           NOT NULL,
    NetAmount    DECIMAL(19,4) NOT NULL,
    Quantity     INT           NOT NULL,
    SalesCount   BIGINT        NOT NULL,
    CONSTRAINT PK_AggSales PRIMARY KEY (OrderDateKey, ProductKey)
);
GO
INSERT INTO dw.AggSales (OrderDateKey, ProductKey, NetAmount, Quantity, SalesCount)
SELECT OrderDateKey, ProductKey,
       CAST(SUM(NetAmount) AS DECIMAL(19,4)), SUM(Quantity), COUNT_BIG(*)
FROM dw.FactSales
GROUP BY OrderDateKey, ProductKey;
GO
CREATE VIEW pbi.[Sales Agg] AS
SELECT OrderDateKey, ProductKey, NetAmount, Quantity, SalesCount FROM dw.AggSales;
GO
```

**In Power BI:**
1. Add `Sales Agg` as Import. Keep `Sales` as DirectQuery: the detail table cannot be Import.
2. Set the shared dimensions (`Date`, `Product`) to Dual, and relate them to both tables.
3. In **Manage aggregations**, map each column:

| Aggregation column | Summarization | Detail |
|---|---|---|
| OrderDateKey, ProductKey | GroupBy | Sales, same column |
| NetAmount, Quantity | Sum | Sales, same column |
| SalesCount | Count table rows | Sales |

```sql
-- The aggregation and the detail must agree, or totals change as users drill. Expect no rows.
SELECT ISNULL(a.OrderDateKey, f.OrderDateKey) AS OrderDateKey, a.NetAmount AS agg_amount, f.NetAmount AS detail_amount
FROM (SELECT OrderDateKey, SUM(NetAmount) AS NetAmount FROM dw.AggSales GROUP BY OrderDateKey) a
FULL JOIN (SELECT OrderDateKey, SUM(NetAmount) AS NetAmount FROM dw.FactSales GROUP BY OrderDateKey) f
       ON f.OrderDateKey = a.OrderDateKey
WHERE a.OrderDateKey IS NULL OR f.OrderDateKey IS NULL OR a.NetAmount <> f.NetAmount;
```

**Key rules:**
- This example cannot answer a question by customer, so those visuals go to DirectQuery. Choose the grain from the visuals people use most.
- Rebuild the summary and refresh Power BI together. The imported copy is only as fresh as its last refresh, while the detail is live.
- Distinct counts do not add up across groups, so a summed distinct count is wrong.
- Row-level security must filter both tables. Power BI does not allow a rule on the aggregation table alone.
