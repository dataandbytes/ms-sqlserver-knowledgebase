---
name: sqlserver-bi-reporting
description: "T-SQL for reports, dashboards and analytics on SQL Server. Read this before writing any query that groups, ranks, compares periods or works with dates or event sequences, because the usual patterns fail on ties, gaps, NULLs and time boundaries. Covers running totals, moving averages, year-over-year, YTD, totals with ROLLUP, date buckets, calendar tables, gap filling, streaks, sessions and timeouts, cohorts, top N per group, PIVOT and UNPIVOT. For Power BI models use sqlserver-power-bi instead."
license: MIT
---

# SQL Server BI and Reporting Queries

1. Pick the topics below that match the task and read those files before writing SQL. Usually one to three are enough.
2. Check the target SQL Server version. Features marked `2022+` or `2025` fail on older versions, so use the older pattern when the version is lower. If the version matters and is unknown, ask or state the assumption.
3. Adapt the examples to the user's schema. Table and column names in the files are illustrative.
4. Blocks fenced as `sql fragment` are deliberately incomplete or show a mistake. Do not copy them as they are.

## Check before answering

These run or look right, and are wrong:

- Ties: give `ROW_NUMBER` and running totals a unique `ORDER BY`, and write `ROWS UNBOUNDED PRECEDING`. The default frame adds tied rows together.
- Elapsed time: `DATEDIFF(minute, a, b) > 30` counts minute boundaries. Use `b > DATEADD(minute, 30, a)`.
- Date ranges: use `>= @Start` and `< DATEADD(day, 1, @End)`, so the last day is complete.
- Totals: test `GROUPING(col) = 1` for labels, and divide summed parts for ratios.
- Missing periods: `LAG` and row frames count rows, not dates. Join to a calendar first.
- Weekdays: `DATEPART(weekday, d)` depends on `DATEFIRST`.

## Topics

- [00-multi-level-aggregation](references/00-multi-level-aggregation.md): Producing subtotals, grand totals, or multi-dimensional aggregations in a single query pass.
- [01-window-functions](references/01-window-functions.md): Ranking rows, computing running totals, moving averages, year-over-year comparisons, or any calculation that needs values from other rows.
- [02-date-bucketing](references/02-date-bucketing.md): Truncating dates to a period boundary, grouping into fixed-width time buckets, or writing SARGable date range filters.
- [03-time-series-patterns](references/03-time-series-patterns.md): Computing YTD totals, building cohort retention tables, or joining to historical data at a specific point in time.
- [04-calendar-table](references/04-calendar-table.md): Creating or querying a calendar table, calculating business days between dates, or filling gaps in a date-based time series.
- [05-tally-tables](references/05-tally-tables.md): Generating a sequence of numbers or dates without a stored table, splitting strings, or generating a date spine for gap filling.
- [06-gaps-and-islands](references/06-gaps-and-islands.md): Finding consecutive sequences, identifying gaps in a series, detecting session boundaries, or tracking status change streaks.
- [07-pivot-unpivot](references/07-pivot-unpivot.md): Rotating rows to columns (pivot), rotating columns to rows (unpivot), or building a dynamic pivot with data-driven column names.
- [08-common-mistakes](references/08-common-mistakes.md): Quick reference for known BI query pitfalls when reviewing or debugging reporting queries.
- [09-real-world-scenarios](references/09-real-world-scenarios.md): You need a complete, business-framed report that combines multiple BI techniques rather than a single isolated pattern.
