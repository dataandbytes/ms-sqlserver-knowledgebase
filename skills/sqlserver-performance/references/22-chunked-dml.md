---
topic: Chunked DML for large INSERT/UPDATE/DELETE
keywords: [batch delete, chunked update, DELETE TOP, WHILE loop, lock escalation, transaction log, large delete]
use_when: You are writing a large DELETE/UPDATE that bloats the log or escalates to a table lock.
---

# Chunked DML

Any operation affecting more than ~10,000 rows should be chunked. A single large DML reserves log space for the entire operation, may escalate row locks to a table lock (blocking everyone), and blocks rollback for minutes if cancelled. Use `DELETE TOP (N)` / `UPDATE TOP (N)` in a WHILE loop — each iteration is its own autocommit.

```sql
DECLARE @RowsAffected INT = 1;
WHILE @RowsAffected > 0
BEGIN
    DELETE TOP (4000) FROM dbo.AuditLog WHERE LoggedAt < DATEADD(day, -90, SYSDATETIME());
    SET @RowsAffected = @@ROWCOUNT;
    -- WAITFOR DELAY '00:00:00.100';   -- optional: yield to other workloads
END;
```

**Chunk size:** start at 4,000. `TOP (5000)` reaches the 5,000-lock threshold, so each full chunk can lock the whole table. Locks are counted separately for each index, so extra nonclustered indexes do not lower the safe size, but they do add log volume. Monitor `WRITELOG` and reduce if log I/O is the bottleneck.

To archive while deleting, use one `DELETE ... OUTPUT INTO`, so each chunk copies exactly the rows it deletes:

```sql
DECLARE @Rows INT = 1;
WHILE @Rows > 0
BEGIN
    DELETE TOP (4000) FROM dbo.Orders
    OUTPUT deleted.OrderID, deleted.CustomerID, deleted.TotalAmt, deleted.OrderDate
        INTO dbo.OrderArchive (OrderID, CustomerID, TotalAmt, OrderDate)
    WHERE OrderDate < DATEADD(year, -7, SYSDATETIME());
    SET @Rows = @@ROWCOUNT;
END;
```

Do not write it as `INSERT ... SELECT TOP (n)` followed by `DELETE ... SELECT TOP (n)`. Without a unique `ORDER BY` the two `TOP`s can pick different rows, so orders are deleted that were never archived, even inside a transaction. The `OUTPUT INTO` target cannot have enabled triggers or take part in a foreign key; if it does, collect the keys in a temp table first and use them for both statements.
