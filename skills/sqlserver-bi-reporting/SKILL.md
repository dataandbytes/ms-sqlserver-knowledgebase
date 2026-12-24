---
name: sqlserver-bi-reporting
description: "T-SQL patterns for reports, dashboards and Power BI sources on SQL Server. Use for running totals, moving averages, year-over-year and YTD, ROLLUP and GROUPING SETS, date bucketing, calendar tables and date dimensions, gap filling, gaps and islands, cohort retention, sessions, PIVOT and UNPIVOT."
---

# SQL Server BI and Reporting Queries

1. Pick the topics below that match the task and read those files before writing SQL. Usually one to three are enough.
2. Check the target SQL Server version. Features marked `2022+` or `2025` fail on older versions, so use the older pattern when the version is lower. If the version matters and is unknown, ask or state the assumption.
3. Adapt the examples to the user's schema. Table and column names in the files are illustrative.
4. Blocks fenced as `sql fragment` are deliberately incomplete or show a mistake. Do not copy them as they are.

## Topics

- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/00-multi-level-aggregation.md`: Producing subtotals, grand totals, or multi-dimensional aggregations in a single query pass.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/01-window-functions.md`: Ranking rows, computing running totals, moving averages, year-over-year comparisons, or any calculation that needs values from other rows.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/02-date-bucketing.md`: Truncating dates to a period boundary, grouping into fixed-width time buckets, or writing SARGable date range filters.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/03-time-series-patterns.md`: Computing YTD totals, building cohort retention tables, or joining to historical data at a specific point in time.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/04-calendar-table.md`: Creating or querying a calendar table, calculating business days between dates, or filling gaps in a date-based time series.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/05-tally-tables.md`: Generating a sequence of numbers or dates without a stored table, splitting strings, or generating a date spine for gap filling.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/06-gaps-and-islands.md`: Finding consecutive sequences, identifying gaps in a series, detecting session boundaries, or tracking status change streaks.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/07-pivot-unpivot.md`: Rotating rows to columns (pivot), rotating columns to rows (unpivot), or building a dynamic pivot with data-driven column names.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/08-common-mistakes.md`: Quick reference for known BI query pitfalls when reviewing or debugging reporting queries.
- `${CLAUDE_PLUGIN_ROOT}/mssql-bireporting/rag-chunks/09-real-world-scenarios.md`: You need a complete, business-framed report that combines multiple BI techniques rather than a single isolated pattern.
