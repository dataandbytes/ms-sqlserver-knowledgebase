---
topic: Whether a calculation belongs in SQL Server, Power Query or DAX
keywords: [SQL or DAX, measure, calculated column, ratio, additive, distinct count, semi-additive, margin, business logic]
use_when: Deciding where a Power BI calculation should live, or fixing a ratio, average or distinct count that is wrong in totals.
---

# SQL or DAX

Compute as far upstream as you can, but anything that depends on what the user selects must be a DAX measure.

| Calculation | Where | Why |
|---|---|---|
| Line amount, cleaned text, category, age band | SQL view or table | Fixed per row, reusable by every tool |
| Ratios, margins, shares | DAX measure | Must be recalculated for each total |
| Distinct count of customers | DAX measure | Does not add up across months |
| Year to date, same period last year | DAX measure | Depends on the date filter |
| Closing balance | Snapshot in SQL, measure in DAX | Adds across accounts, not across time |
| Ranking that ignores filters | SQL | Fixed for all users |
| Ranking within the current selection | DAX measure | Changes with slicers |

The classic error is storing a ratio per row and averaging it:

```sql
WITH s AS (
    SELECT * FROM (VALUES (1000.0, 900.0), (10.0, 1.0)) v (NetAmount, CostAmount)
)
SELECT AVG((NetAmount - CostAmount) / NetAmount)                    AS wrong_margin,   -- 0.50
       (SUM(NetAmount) - SUM(CostAmount)) / SUM(NetAmount)          AS right_margin    -- 0.11
FROM s;
```

Store the additive parts and divide in a measure:

```dax
Net Amount  := SUM ( 'Sales'[Net Amount] )
Cost Amount := SUM ( 'Sales'[Cost Amount] )
Margin %    := DIVIDE ( [Net Amount] - [Cost Amount], [Net Amount] )
Net Amount LY := CALCULATE ( [Net Amount], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

**Key rules:**
- Prefer a column in SQL to a DAX calculated column. SQL columns fold, compress better in Import and can be indexed.
- Never import a pre-computed percentage or average as the only source. Bring the numerator and denominator.
- Define each measure once in the shared model, not in each report.
