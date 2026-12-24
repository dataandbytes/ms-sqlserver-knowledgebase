---
name: sqlserver-reference
description: "Reference for core T-SQL and SQL Server administration. Use when writing or reviewing T-SQL for SQL Server or Azure SQL: tables, constraints, SELECT, MERGE, CTEs, views, stored procedures, functions, partitioning, error handling, security (RLS, masking, TDE), temporal tables, CDC, JSON, dynamic SQL, backup and restore, availability groups, SQL Agent, or SQL Server 2022 and 2025 features. For slow queries use sqlserver-performance instead."
---

# SQL Server Reference

1. Pick the topics below that match the task and read those files before writing SQL. Usually one to three are enough.
2. Check the target SQL Server version. Features marked `2022+` or `2025` fail on older versions, so use the older pattern when the version is lower. If the version matters and is unknown, ask or state the assumption.
3. Adapt the examples to the user's schema. Table and column names in the files are illustrative.
4. Blocks fenced as `sql fragment` are deliberately incomplete or show a mistake. Do not copy them as they are.

## Topics

- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/00-ddl-tables-constraints.md`: You need to define or modify a table, add a column idempotently, create a sequence, or understand constraint types.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/01-dql-select-syntax.md`: Writing SELECT queries with pagination, correlated subqueries as inline tables, set operations, or column pivoting.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/02-dml-insert-update-delete-merge.md`: Writing INSERT/UPDATE/DELETE with auditing via OUTPUT, or MERGE for upsert/sync patterns.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/03-bulk-operations.md`: Loading large datasets efficiently, choosing between BULK INSERT and BCP, or enabling minimal logging for bulk imports.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/04-ctes.md`: Structuring multi-step queries, traversing hierarchies (org chart, category tree, BOM), or breaking up complex joins.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/05-views.md`: Creating a view for read access, materializing an aggregate on disk as an indexed view, or preventing bad inserts through a view.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/06-stored-procedures.md`: Creating a stored procedure, passing a set of rows as input via TVP, or fixing parameter sniffing on a variable-selectivity query.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/07-user-defined-functions.md`: Creating a reusable SQL function, replacing a scalar UDF with an inline TVF for performance, or checking UDF inlining eligibility.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/08-indexes.md`: Creating an index to fix a Key Lookup or scan, choosing between REBUILD and REORGANIZE, finding missing or unused indexes.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/09-columnstore-indexes.md`: Adding analytics performance to a DW or OLTP table, checking rowgroup health, or forcing delta store compression.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/10-partitioning.md`: Partitioning a large table by date or key range, implementing a sliding window for data archival, or switching in/out partitions.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/11-transactions-locking.md`: Writing multi-statement transactions, choosing an isolation level, applying lock hints, enabling RCSI, or detecting deadlock graphs.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/12-error-handling.md`: Wrapping T-SQL in error handling, re-throwing errors, or ensuring transactions roll back automatically on error.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/13-dbcc-commands.md`: Running database consistency checks, finding the oldest open transaction, shrinking a data or log file, or clearing cache for testing.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/14-security.md`: Setting up database users and roles, restricting row access with RLS, masking PII columns, or enabling encryption at rest.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/15-temporal-tables.md`: Creating a table that tracks row history automatically, querying data as it was at a past point in time, or setting history retention.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/16-cdc.md`: Tracking row-level changes (INSERT, UPDATE, DELETE) on a table for ETL, auditing, or incremental loads.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/17-json-xml.md`: Exporting query results as JSON, parsing incoming JSON payloads, indexing a JSON property, or generating XML output.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/18-dynamic-sql.md`: Building a query where column names, table names, or predicate structure are not known at compile time. Always use sp_executesql with parameters : never string concatenation of user input.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/19-linked-servers.md`: Querying data across SQL Server instances or from OLE DB sources (Oracle, Excel, CSV), setting up a linked server connection.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/20-performance-diagnostics.md`: Diagnosing high CPU, identifying top queries, measuring waits, finding blocking sessions, or detecting memory spills.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/21-query-store.md`: Enabling Query Store, finding queries whose plans regressed, forcing a known-good plan, or enabling automatic plan correction.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/22-extended-events.md`: Creating an XE session to capture slow queries or deadlocks, reading from a ring buffer.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/23-tempdb.md`: Sizing or checking TempDB files, diagnosing version store bloat from long-running transactions.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/24-backup-restore.md`: Running or scripting backups, restoring a database to a point in time, verifying backup integrity, or using S3 as backup target (SQL Server 2022+).
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/25-high-availability.md`: Creating or monitoring an Always On AG, routing read queries to a readable secondary, or using Contained AGs (SQL Server 2022+).
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/26-sql-agent.md`: Creating automated maintenance or ETL jobs via T-SQL, setting up alerts, monitoring job history, or managing job schedules.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/27-sql-server-2022-features.md`: Using any SQL Server 2022+ syntax or feature.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/28-sql-server-2025-vector-search.md`: Storing and searching embedding vectors in SQL Server 2025+ for semantic search or AI similarity queries.
- `${CLAUDE_PLUGIN_ROOT}/mssql-server/rag-chunks/29-common-mistakes.md`: Quick reference for known T-SQL pitfalls when reviewing or debugging code.
