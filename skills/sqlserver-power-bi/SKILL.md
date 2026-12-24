---
name: sqlserver-power-bi
description: "Design, tune and troubleshoot Power BI models that read from SQL Server. Use for storage mode choice, star schemas and reporting views, date tables, query folding and Power Query M, incremental refresh, DirectQuery performance, aggregation tables, row-level security, choosing between SQL and DAX, model size, or Power BI totals that do not match SQL Server."
license: MIT
---

# Power BI on SQL Server

1. Pick the topics below that match the task and read those files before answering. Usually one to three are enough.
2. Find out the storage mode (Import, DirectQuery or composite), the SQL Server version and the Power BI licence. Much of the advice depends on them. If one is unknown and matters, ask or state the assumption.
3. The topics share one example: tables in the `dw` schema and views in `pbi`. Adapt the names to the user's schema.
4. Blocks fenced as `sql fragment` show a mistake or a setting to review first. Do not copy them as they are.
5. For general T-SQL reporting patterns or slow queries outside Power BI, use sqlserver-bi-reporting or sqlserver-performance if available.

To build a new model from scratch, read 00, 01 and 02 in order. To review an existing one, start with 11.

## Topics

- [00-storage-mode](references/00-storage-mode.md): Deciding how a Power BI model should connect to SQL Server, or questioning whether DirectQuery is really needed.
- [01-date-dimension](references/01-date-dimension.md): Creating the date table for a Power BI model, fixing time intelligence, or adding fiscal periods or a second date role.
- [02-star-schema](references/02-star-schema.md): Designing the SQL Server tables and views that feed a Power BI model, or fixing a model built on one wide table or on source system tables.
- [03-query-folding](references/03-query-folding.md): A Power BI refresh is slow or pulls whole tables, a Power Query step may not fold, or you are embedding a native SQL query.
- [04-incremental-refresh](references/04-incremental-refresh.md): Setting up or troubleshooting Power BI incremental refresh on a SQL Server fact table, or indexing the source for it.
- [05-directquery-tuning](references/05-directquery-tuning.md): DirectQuery visuals are slow, time out or fail with a row limit, or you are preparing a SQL Server source for DirectQuery.
- [06-aggregations](references/06-aggregations.md): A DirectQuery fact is too slow for summary visuals but too large to import, and you want Power BI to use a small imported summary automatically.
- [07-row-level-security](references/07-row-level-security.md): Restricting which rows each Power BI user sees, or deciding whether the model or SQL Server should enforce it.
- [08-sql-or-dax](references/08-sql-or-dax.md): Deciding where a Power BI calculation should live, or fixing a ratio, average or distinct count that is wrong in totals.
- [09-model-size](references/09-model-size.md): An Import model is too large, refreshes slowly or runs out of memory, or you are choosing which columns to expose.
- [10-validation-and-monitoring](references/10-validation-and-monitoring.md): Power BI totals do not match SQL Server, a relationship or refresh fails, or you need to see what Power BI is running on the server.
- [11-common-mistakes](references/11-common-mistakes.md): Reviewing a Power BI solution built on SQL Server, or checking a design before release.
