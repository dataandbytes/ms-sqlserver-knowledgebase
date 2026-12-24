---
name: sqlserver-performance
description: "Diagnose and fix slow SQL Server queries and server load. Read this before suggesting an index, hint, rewrite or diagnostic (DMV) query for SQL Server, because system view columns are easy to get wrong. Covers execution plans, wait statistics, index and columnstore design, key lookups, statistics, cardinality estimates, parameter sniffing, Query Store, blocking, deadlocks, RCSI, tempdb, and large deletes and loads that bloat the log."
license: MIT
---

# SQL Server Performance Tuning

1. Pick the topics below that match the task and read those files before writing SQL. Usually one to three are enough.
2. Check the target SQL Server version. Features marked `2022+` or `2025` fail on older versions, so use the older pattern when the version is lower. If the version matters and is unknown, ask or state the assumption.
3. Adapt the examples to the user's schema. Table and column names in the files are illustrative.
4. Blocks fenced as `sql fragment` are deliberately incomplete or show a mistake. Do not copy them as they are.

If the cause of a slow query is not known yet, start with [00-diagnostic-flowchart](references/00-diagnostic-flowchart.md).

## Check before answering

These run or look right, and are wrong:

- Copy system view column names from the topic. Do not guess them.
- Re-enable a constraint with `WITH CHECK CHECK CONSTRAINT`, or the optimizer will not trust it.
- Match parameter types to column types. `NVARCHAR` against a `VARCHAR` column can force a scan.
- On Standard edition, an indexed view is used only with `WITH (NOEXPAND)`.

## Topics

- [00-diagnostic-flowchart](references/00-diagnostic-flowchart.md): A SQL Server query is slow and you do not yet know the cause; you need a starting sequence.
- [01-capturing-execution-plans](references/01-capturing-execution-plans.md): You need to capture a query's plan or measure its I/O and CPU cost.
- [02-plan-operators](references/02-plan-operators.md): You are interpreting operators in an execution plan or deciding which is the bottleneck.
- [03-cardinality-estimation](references/03-cardinality-estimation.md): Estimated rows differ from actual rows, or a query regressed after a compatibility-level upgrade.
- [04-intelligent-query-processing](references/04-intelligent-query-processing.md): You are using or disabling IQP features, or wondering why a plan self-corrects between runs.
- [05-query-store-plan-regression](references/05-query-store-plan-regression.md): A query that used to be fast regressed, or you want to pin a known-good plan.
- [06-plan-cache-analysis](references/06-plan-cache-analysis.md): You want to find the most expensive queries server-wide or diagnose plan cache bloat.
- [07-clustered-index-selection](references/07-clustered-index-selection.md): You are designing a table's clustered key or evaluating an existing one (e.g. a GUID clustered key).
- [08-covering-and-composite-indexes](references/08-covering-and-composite-indexes.md): A query has a Key Lookup, or you are deciding column order for a multi-column index.
- [09-filtered-indexes](references/09-filtered-indexes.md): You want to index a subset of rows (active/pending rows, non-NULL values) or a partial unique constraint.
- [10-over-indexing](references/10-over-indexing.md): A table has many indexes, writes are slow, or you want to find indexes safe to drop.
- [11-fragmentation-fill-factor](references/11-fragmentation-fill-factor.md): You are running index maintenance, or deciding rebuild vs reorganize and what fill factor to set.
- [12-missing-index-dmvs](references/12-missing-index-dmvs.md): You want index recommendations from the optimizer, or are evaluating a missing-index suggestion.
- [13-statistics-and-histogram](references/13-statistics-and-histogram.md): You are reading a statistics histogram or want to know how the optimizer uses statistics.
- [14-stats-auto-update-thresholds](references/14-stats-auto-update-thresholds.md): Auto-update statistics seems to never fire on a large table, or you are tuning stats freshness.
- [15-ascending-key-and-stats-fixes](references/15-ascending-key-and-stats-fixes.md): Recent-date queries estimate 1 row, or you need to choose UPDATE STATISTICS options.
- [16-wait-stats-methodology](references/16-wait-stats-methodology.md): You are running a wait-stats analysis and need the correct delta methodology.
- [17-wait-type-reference](references/17-wait-type-reference.md): You have a dominant wait type and need to know its cause and fix.
- [18-tempdb-and-memory-config](references/18-tempdb-and-memory-config.md): You see PAGELATCH_EX contention on tempdb, or are configuring tempdb files / max server memory.
- [19-isolation-levels-and-rcsi](references/19-isolation-levels-and-rcsi.md): You are choosing an isolation level, or considering RCSI to eliminate reader/writer blocking.
- [20-lock-modes-escalation-hints](references/20-lock-modes-escalation-hints.md): You are reasoning about lock compatibility, escalation thresholds, or which lock hint to use.
- [21-deadlocks-and-blocking](references/21-deadlocks-and-blocking.md): You are diagnosing deadlocks (error 1205) or a blocking chain, or considering NOLOCK.
- [22-chunked-dml](references/22-chunked-dml.md): You are writing a large DELETE/UPDATE that bloats the log or escalates to a table lock.
- [23-minimal-logging-and-bulk-insert](references/23-minimal-logging-and-bulk-insert.md): You are doing a bulk load and want to reduce transaction log volume.
- [24-partition-switching-and-log-management](references/24-partition-switching-and-log-management.md): You are archiving large data fast, or managing transaction log size/latency.
- [25-sargability](references/25-sargability.md): A query forces a scan because of how the WHERE clause is written.
- [26-parameter-sniffing](references/26-parameter-sniffing.md): A stored procedure is fast for some parameter values and slow for others.
- [27-temp-tables-vs-table-variables](references/27-temp-tables-vs-table-variables.md): You are choosing between a temp table, a table variable, or a CTE for an intermediate result.
- [28-common-mistakes](references/28-common-mistakes.md): You want a quick checklist of frequent performance anti-patterns and their corrections.
