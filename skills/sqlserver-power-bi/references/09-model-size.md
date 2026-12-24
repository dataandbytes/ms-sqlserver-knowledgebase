---
topic: Reducing Power BI Import model size from the SQL Server side
keywords: [model size, VertiPaq, cardinality, distinct values, split datetime, data types, column pruning, auto date/time, memory]
use_when: An Import model is too large, refreshes slowly or runs out of memory, or you are choosing which columns to expose.
---

# Model Size

Import stores each column separately and compresses repeated values. Columns with many distinct values cost the most.

```sql
-- Distinct values per column of one table. Uses approximate counts (SQL Server 2019+); reads the whole table.
DECLARE @table SYSNAME = N'dw.FactSales', @sql NVARCHAR(MAX);

SELECT @sql = STRING_AGG(CAST(
           N'SELECT ' + QUOTENAME(name, '''') + N' AS column_name, APPROX_COUNT_DISTINCT('
           + QUOTENAME(name) + N') AS distinct_values FROM ' + @table AS NVARCHAR(MAX)), N' UNION ALL ')
FROM sys.columns
WHERE object_id = OBJECT_ID(@table);

SET @sql += N' ORDER BY distinct_values DESC;';
EXEC sys.sp_executesql @sql;
```

What to do with the columns at the top of the list:

| Column | Action |
|---|---|
| Fact table identity or GUID | Drop it, unless a report shows it |
| Date and time to the second | Split into a date key and a time rounded to what reports need |
| Decimal with unused precision | Round to the precision people read |
| Free text, comments | Drop, or keep in a DirectQuery detail table |
| Order number shown only on drill-through | Move to a DirectQuery detail table |

```sql
-- A narrower view for Import: no identity, time rounded to the hour
CREATE VIEW pbi.[Sales Import] AS
SELECT OrderDateKey, CustomerKey, ProductKey,
       DATEADD(HOUR, DATEDIFF(HOUR, 0, OrderDateTime), 0) AS OrderHour,
       Quantity, CAST(NetAmount AS DECIMAL(19,2)) AS [Net Amount]
FROM dw.FactSales;
GO
```

**Key rules:**
- Remove before you optimize. A column no visual or measure uses should not be in the view.
- Turn off Auto date/time and use one date table.
- Rounding each row can change the total slightly. Agree on the precision with the report's owner.
- Measure the real effect with the VertiPaq Analyzer view in DAX Studio, since compression depends on the data.
- Keep the full date and time column if incremental refresh filters on it.
