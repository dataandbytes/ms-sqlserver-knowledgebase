---
topic: Date dimension for Power BI in SQL Server, marked as a date table, with sort columns and fiscal periods
keywords: [date table, date dimension, DimDate, mark as date table, time intelligence, fiscal year, sort by column, contiguous dates, role-playing]
use_when: Creating the date table for a Power BI model, fixing time intelligence, or adding fiscal periods or a second date role.
---

# Date Dimension for Power BI

Works on SQL Server 2016 and later. The two `CREATE SCHEMA` statements are used by the other Power BI topics too.

```sql
CREATE SCHEMA dw;
GO
CREATE SCHEMA pbi;
GO

CREATE TABLE dw.DimDate (
    DateKey       INT          NOT NULL CONSTRAINT PK_DimDate PRIMARY KEY,  -- yyyymmdd
    [Date]        DATE         NOT NULL CONSTRAINT UQ_DimDate_Date UNIQUE,
    CalendarYear  SMALLINT     NOT NULL,
    QuarterNo     TINYINT      NOT NULL,
    MonthNo       TINYINT      NOT NULL,
    MonthLabel    CHAR(8)      NOT NULL,   -- 'Jan 2024'
    MonthSort     INT          NOT NULL,   -- 202401, the sort column for MonthLabel
    WeekdayNo     TINYINT      NOT NULL,   -- 1 = Monday, under any DATEFIRST
    IsWeekend     BIT          NOT NULL,
    FiscalYear    SMALLINT     NOT NULL,   -- named for the year it ends in; starts 1 July
    FiscalQuarter TINYINT      NOT NULL
);
GO

DECLARE @From DATE = '2022-01-01', @To DATE = '2027-12-31';  -- whole years only

WITH L0 AS (SELECT 1 AS c UNION ALL SELECT 1),
     L1 AS (SELECT 1 AS c FROM L0 a CROSS JOIN L0 b),
     L2 AS (SELECT 1 AS c FROM L1 a CROSS JOIN L1 b),
     L3 AS (SELECT 1 AS c FROM L2 a CROSS JOIN L2 b),
     L4 AS (SELECT 1 AS c FROM L3 a CROSS JOIN L3 b),        -- 65,536 rows
     N  AS (SELECT ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) - 1 AS n FROM L4),
     D  AS (SELECT DATEADD(DAY, n, @From) AS d FROM N WHERE n <= DATEDIFF(DAY, @From, @To))
INSERT INTO dw.DimDate
SELECT YEAR(d) * 10000 + MONTH(d) * 100 + DAY(d),
       d,
       YEAR(d),
       DATEPART(QUARTER, d),
       MONTH(d),
       CONCAT(SUBSTRING('JanFebMarAprMayJunJulAugSepOctNovDec', MONTH(d) * 3 - 2, 3), ' ', YEAR(d)),
       YEAR(d) * 100 + MONTH(d),
       w.WeekdayNo,
       CASE WHEN w.WeekdayNo >= 6 THEN 1 ELSE 0 END,
       YEAR(d) + CASE WHEN MONTH(d) >= 7 THEN 1 ELSE 0 END,
       (MONTH(d) + 5) % 12 / 3 + 1
FROM D
CROSS APPLY (SELECT (DATEPART(WEEKDAY, d) + @@DATEFIRST - 2) % 7 + 1 AS WeekdayNo) w;
GO

CREATE VIEW pbi.[Date] AS
SELECT DateKey, [Date], CalendarYear AS [Year], QuarterNo AS [Quarter],
       MonthLabel AS [Month], MonthSort, WeekdayNo, IsWeekend,
       FiscalYear AS [Fiscal Year], FiscalQuarter AS [Fiscal Quarter]
FROM dw.DimDate;
GO
```

```sql
-- Power BI rejects a date table with gaps, duplicates or NULLs. This must return no rows.
SELECT MIN([Date]) AS first_date, MAX([Date]) AS last_date, COUNT(*) AS day_count
FROM dw.DimDate
HAVING COUNT(*) <> DATEDIFF(DAY, MIN([Date]), MAX([Date])) + 1;
```

**In Power BI:**
1. Mark `Date` as a date table on the `[Date]` column. This is required for classic time intelligence when relationships use the integer `DateKey`.
2. Set `Month` to sort by `MonthSort`, or months sort alphabetically. Every `Month` value must map to one `MonthSort` value, which is why the label includes the year.
3. Turn off Auto date/time. It adds a hidden table for each date column.

**Key rules:**
- Cover whole years, from the first fact date to the last date in any plan or forecast.
- Do not add an "unknown" row such as 1900-01-01: it breaks the contiguous range. Leave missing dates as NULL in the fact.
- For order date and ship date, either use one table with an inactive relationship and `USERELATIONSHIP`, or import a second copy with its own column names. Use the copy when people filter by both at once.
