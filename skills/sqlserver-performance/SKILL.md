---
name: sqlserver-performance
description: "Diagnose and fix slow SQL Server queries. Use for execution plans, wait statistics, index design, key lookups, statistics, cardinality estimates, parameter sniffing, Query Store regressions, blocking, deadlocks, RCSI, tempdb contention, or large deletes and loads that bloat the transaction log."
---

# SQL Server Performance Tuning

1. Pick the topics below that match the task and read those files before writing SQL. Usually one to three are enough.
2. Check the target SQL Server version. Features marked `2022+` or `2025` fail on older versions, so use the older pattern when the version is lower. If the version matters and is unknown, ask or state the assumption.
3. Adapt the examples to the user's schema. Table and column names in the files are illustrative.
4. Blocks fenced as `sql fragment` are deliberately incomplete or show a mistake. Do not copy them as they are.

If the cause of a slow query is not known yet, start with `00-diagnostic-flowchart.md`.

## Topics

- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/00-diagnostic-flowchart.md`: A SQL Server query is slow and you do not yet know the cause; you need a starting sequence.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/01-capturing-execution-plans.md`: You need to capture a query's plan or measure its I/O and CPU cost.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/02-plan-operators.md`: You are interpreting operators in an execution plan or deciding which is the bottleneck.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/03-cardinality-estimation.md`: Estimated rows differ from actual rows, or a query regressed after a compatibility-level upgrade.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/04-intelligent-query-processing.md`: You are using or disabling IQP features, or wondering why a plan self-corrects between runs.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/05-query-store-plan-regression.md`: A query that used to be fast regressed, or you want to pin a known-good plan.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/06-plan-cache-analysis.md`: You want to find the most expensive queries server-wide or diagnose plan cache bloat.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/07-clustered-index-selection.md`: You are designing a table's clustered key or evaluating an existing one (e.g. a GUID clustered key).
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/08-covering-and-composite-indexes.md`: A query has a Key Lookup, or you are deciding column order for a multi-column index.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/09-filtered-indexes.md`: You want to index a subset of rows (active/pending rows, non-NULL values) or a partial unique constraint.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/10-over-indexing.md`: A table has many indexes, writes are slow, or you want to find indexes safe to drop.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/11-fragmentation-fill-factor.md`: You are running index maintenance, or deciding rebuild vs reorganize and what fill factor to set.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/12-missing-index-dmvs.md`: You want index recommendations from the optimizer, or are evaluating a missing-index suggestion.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/13-statistics-and-histogram.md`: You are reading a statistics histogram or want to know how the optimizer uses statistics.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/14-stats-auto-update-thresholds.md`: Auto-update statistics seems to never fire on a large table, or you are tuning stats freshness.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/15-ascending-key-and-stats-fixes.md`: Recent-date queries estimate 1 row, or you need to choose UPDATE STATISTICS options.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/16-wait-stats-methodology.md`: You are running a wait-stats analysis and need the correct delta methodology.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/17-wait-type-reference.md`: You have a dominant wait type and need to know its cause and fix.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/18-tempdb-and-memory-config.md`: You see PAGELATCH_EX contention on tempdb, or are configuring tempdb files / max server memory.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/19-isolation-levels-and-rcsi.md`: You are choosing an isolation level, or considering RCSI to eliminate reader/writer blocking.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/20-lock-modes-escalation-hints.md`: You are reasoning about lock compatibility, escalation thresholds, or which lock hint to use.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/21-deadlocks-and-blocking.md`: You are diagnosing deadlocks (error 1205) or a blocking chain, or considering NOLOCK.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/22-chunked-dml.md`: You are writing a large DELETE/UPDATE that bloats the log or escalates to a table lock.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/23-minimal-logging-and-bulk-insert.md`: You are doing a bulk load and want to reduce transaction log volume.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/24-partition-switching-and-log-management.md`: You are archiving large data fast, or managing transaction log size/latency.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/25-sargability.md`: A query forces a scan because of how the WHERE clause is written.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/26-parameter-sniffing.md`: A stored procedure is fast for some parameter values and slow for others.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/27-temp-tables-vs-table-variables.md`: You are choosing between a temp table, a table variable, or a CTE for an intermediate result.
- `${CLAUDE_PLUGIN_ROOT}/mssql-performancetuning/rag-chunks/28-common-mistakes.md`: You want a quick checklist of frequent performance anti-patterns and their corrections.
