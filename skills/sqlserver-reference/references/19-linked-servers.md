---
topic: Linked servers : create, query, OPENQUERY, OPENROWSET, security
keywords: [linked server, OPENQUERY, OPENROWSET, sp_addlinkedserver, sp_addlinkedsrvlogin, four-part name, distributed query, pass-through]
use_when: Querying data across SQL Server instances or from OLE DB sources (Oracle, Excel, CSV), setting up a linked server connection.
---

# Linked Servers

```sql
-- Create a linked server to another SQL Server instance
EXEC sp_addlinkedserver
    @server     = N'SQLPROD',
    @srvproduct = N'',             -- N'SQL Server' does not accept @provider or @datasrc (error 15428)
    @provider   = N'MSOLEDBSQL',
    @datasrc    = N'prodsql.internal\PROD01';

-- Set login mapping (use current login's credentials)
EXEC sp_addlinkedsrvlogin
    @rmtsrvname  = N'SQLPROD',
    @useself     = N'True';

-- Query via four-part name (SQL Server decides how much of the query runs remotely)
SELECT * FROM SQLPROD.YourDB.dbo.Orders WHERE OrderDate >= '2025-01-01';

-- Query via OPENQUERY (the whole text always runs on the remote server)
SELECT * FROM OPENQUERY(SQLPROD, '
    SELECT OrderID, OrderDate, TotalAmount
    FROM YourDB.dbo.Orders
    WHERE OrderDate >= ''2025-01-01''
');

-- OPENROWSET for ad-hoc connections (no linked server needed)
SELECT *
FROM OPENROWSET(
    'MSOLEDBSQL',
    'Server=prodsql\PROD01;Trusted_Connection=yes;',
    'SELECT OrderID, OrderDate FROM YourDB.dbo.Orders'
);

-- OPENROWSET with Excel or CSV
SELECT * FROM OPENROWSET(
    'Microsoft.ACE.OLEDB.12.0',
    'Excel 12.0;Database=D:\reports\inventory.xlsx;',
    'SELECT * FROM [Sheet1$]'
);
```

**Key rules:**
- Prefer `OPENQUERY` for joins, aggregates and complex filters: the text runs entirely on the remote server.
- Four-part names can send simple filters to a remote SQL Server, but joins with local tables, some functions and collation differences can make it fetch the whole table. Check the `Remote Query` operator in the actual plan to see what was sent.
- `OPENQUERY` accepts only a literal string. To pass values, use `EXEC (N'... WHERE CustomerID = ?', @id) AT SQLPROD` (needs the `rpc out` option).
- Use the `MSOLEDBSQL` provider. `SQLNCLI` is deprecated and is not installed with SQL Server 2022 and later. SQL Server 2025 uses driver version 19, which needs an encryption setting.
- A remote procedure call inside a transaction is promoted to a distributed transaction (MSDTC). Turn that off with `EXEC sp_serveroption N'SQLPROD', N'remote proc transaction promotion', N'false'` when the remote work need not be atomic.
- Monitor `sys.dm_exec_requests` for `OLEDB` wait types : they indicate linked server query bottlenecks.
