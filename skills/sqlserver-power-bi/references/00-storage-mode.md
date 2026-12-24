---
topic: Choosing Import, DirectQuery, Dual or a composite model for SQL Server data
keywords: [Power BI, storage mode, Import, DirectQuery, Dual, composite model, refresh, latency, data freshness]
use_when: Deciding how a Power BI model should connect to SQL Server, or questioning whether DirectQuery is really needed.
---

# Storage Mode

Start with Import. Move a table to DirectQuery only for a reason you can name.

| Need | Mode | What it costs |
|---|---|---|
| Fast visuals, full DAX, data can be hours old | Import | Refresh window and model memory |
| Data must be current to the minute, or is too large to import | DirectQuery | Every visual sends SQL; the source must be tuned for it |
| Large detail table, but most visuals are summaries | Composite: Import aggregation table over a DirectQuery fact | More design work |
| Dimension used with both imported and DirectQuery facts | Dual | Is refreshed like Import, so it can lag the DirectQuery fact |
| Mostly history, plus the latest rows live | Incremental refresh with a real-time partition | Premium, Premium Per User or Embedded |

**Questions to settle first:**
1. How old can the data be? "Real time" often means hourly.
2. How many rows, and how many distinct values in the widest columns? Distinct values drive Import size more than rows do.
3. Must SQL Server itself apply per-user security? That needs DirectQuery with single sign-on.
4. Can the source absorb one query per visual, per user, per click?

```sql
-- Size the candidate tables before choosing
SELECT s.name AS schema_name, t.name AS table_name,
       SUM(CASE WHEN p.index_id IN (0, 1) THEN p.row_count ELSE 0 END) AS row_count,
       SUM(p.reserved_page_count) * 8 / 1024 AS reserved_mb
FROM sys.tables t
JOIN sys.schemas s ON s.schema_id = t.schema_id
JOIN sys.dm_db_partition_stats p ON p.object_id = t.object_id
GROUP BY s.name, t.name
ORDER BY reserved_mb DESC;
```

**Key rules:**
- DirectQuery does not make a slow query fast. If the SQL takes 20 seconds, so does the visual.
- A DirectQuery visual fails if an intermediate result passes 1,000,000 rows, and the Power BI service stops queries after about 4 minutes.
- Do not mix modes by accident. Relationships that cross source groups are limited relationships, with different join behaviour.
