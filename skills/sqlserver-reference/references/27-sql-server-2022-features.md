---
topic: SQL Server 2022 new features : IS DISTINCT FROM, GREATEST/LEAST, DATETRUNC, DATE_BUCKET, JSON_OBJECT, GENERATE_SERIES, S3 backup, Contained AG
keywords: [SQL Server 2022, IS DISTINCT FROM, GREATEST, LEAST, DATETRUNC, DATE_BUCKET, JSON_OBJECT, JSON_ARRAY, GENERATE_SERIES, S3 backup, Contained AG, APPROX_PERCENTILE_DISC]
use_when: Using any SQL Server 2022+ syntax or feature.
---

# SQL Server 2022 Features

```sql
-- IS [NOT] DISTINCT FROM: NULL-safe equality (no need for verbose OR IS NULL checks)
SELECT a.OrderID
FROM Sales.Orders a JOIN Staging.Orders b ON b.OrderID = a.OrderID
WHERE a.Status IS DISTINCT FROM b.Status;

-- GREATEST / LEAST across columns
SELECT ProductID,
       GREATEST(Q1, Q2, Q3, Q4) AS HighestAmount,
       LEAST(Q1, Q2, Q3, Q4)    AS LowestAmount
FROM Sales.QuarterlySales;

-- DATETRUNC: truncate to a date part boundary
SELECT DATETRUNC(month, OrderDate) AS MonthStart FROM Sales.Orders;

-- DATE_BUCKET: arbitrary interval bucketing
SELECT DATE_BUCKET(hour, 4, EventTime) AS FourHourBucket FROM Sensors.Events;

-- JSON constructors
SELECT JSON_OBJECT('id': ProductID, 'name': Name, 'price': Price) AS json_row
FROM Production.Product;
SELECT JSON_ARRAY(1, 'two', NULL, GETDATE() NULL ON NULL) AS arr;   -- NULLs are dropped unless you say NULL ON NULL

-- GENERATE_SERIES: inline number/date sequences (replaces stacking CTEs)
SELECT value AS N FROM GENERATE_SERIES(1, 100);
SELECT DATEADD(day, value, '2024-01-01') AS D FROM GENERATE_SERIES(0, 365);   -- 2024 is a leap year: 366 days

-- Approximate percentiles (approximate : fast on large datasets)
SELECT APPROX_PERCENTILE_DISC(0.95) WITHIN GROUP (ORDER BY Duration) AS p95  -- aggregate: no OVER clause
FROM Telemetry.RequestLog;

-- S3 backup
-- The credential is named after the URL prefix, so BACKUP does not mention it
CREATE CREDENTIAL [s3://s3.example.com:9000/bucket]
    WITH IDENTITY = 'S3 Access Key', SECRET = '<AccessKeyID>:<SecretKeyID>';
BACKUP DATABASE YourDB TO URL = 's3://s3.example.com:9000/bucket/YourDB.bak'
    WITH COMPRESSION, CHECKSUM;

-- Contained Availability Group (AG-level logins)
CREATE AVAILABILITY GROUP [YourContainedAG]
WITH (CONTAINED)   -- set at creation; ALTER cannot convert an existing AG
FOR DATABASE YourDB
REPLICA ON
    N'Primary\SQL1' WITH (
        ENDPOINT_URL = 'TCP://primary.internal:5022',
        AVAILABILITY_MODE = SYNCHRONOUS_COMMIT,
        FAILOVER_MODE = AUTOMATIC,
        SEEDING_MODE = AUTOMATIC);
```

**Migration note:** Most of these work on SQL Server 2022 at any recent compatibility level. `GENERATE_SERIES` and the named `WINDOW` clause need `ALTER DATABASE YourDB SET COMPATIBILITY_LEVEL = 160`.
