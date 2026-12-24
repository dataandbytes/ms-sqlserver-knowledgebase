"""Benchmark tasks: a prompt, setup SQL, a check, and known right and wrong answers.

The right answer must pass the check and the wrong one, a mistake that is easy
to make, must fail it. `run.py self-test` verifies both.
"""
import datetime as dt
import re
from collections import namedtuple

Task = namedtuple("Task", "id area prompt setup check right wrong")
TASKS = []

NEWER_THAN_2019 = re.compile(
    r"\b(DATETRUNC|DATE_BUCKET|GENERATE_SERIES|GREATEST|LEAST|IGNORE\s+NULLS|APPROX_PERCENTILE\w*)\b", re.I)


def task(id, area, prompt, setup, check, right, wrong):
    TASKS.append(Task(id, area, " ".join(prompt.split()), setup, check, right, wrong))


def norm(value):
    if value is None or isinstance(value, str):
        return value.strip() if value else value
    if isinstance(value, dt.datetime):
        return value.date().isoformat() if value.time() == dt.time() else value.isoformat(" ")
    if isinstance(value, dt.date):
        return value.isoformat()
    return round(float(value), 2)


def rows(expected):
    """Check that the last result set has exactly these rows, in any order."""
    def check(ctx):
        if not ctx.results:
            return "no result set"
        actual = sorted((tuple(norm(v) for v in r) for r in ctx.results[-1]), key=repr)
        wanted = sorted((tuple(norm(v) for v in r) for r in expected), key=repr)
        return None if actual == wanted else f"expected {wanted[:6]}, got {actual[:6]}"
    return check


def on_2019(check):
    def wrapped(ctx):
        code = re.sub(r"--[^\n]*|/\*.*?\*/", "", ctx.sql, flags=re.S)
        newer = NEWER_THAN_2019.search(code)
        return f"{newer.group(0)} is not available in SQL Server 2019" if newer else check(ctx)
    return wrapped


# ---------------------------------------------------------------- Power BI and reporting
def check_dates(ctx):
    facts = ctx.one("""SELECT COUNT(*), MIN([Date]), MAX([Date]), COUNT(DISTINCT [Date]),
        SUM(CASE WHEN DateKey <> CONVERT(INT, CONVERT(CHAR(8), [Date], 112)) THEN 1 ELSE 0 END),
        SUM(CASE WHEN IsWeekend <> CASE WHEN DATEDIFF(DAY, '19000101', [Date]) % 7 >= 5 THEN 1 ELSE 0 END THEN 1 ELSE 0 END),
        SUM(CASE WHEN FiscalYear <> YEAR(DATEADD(MONTH, 6, [Date])) THEN 1 ELSE 0 END),
        SUM(CASE WHEN FiscalQuarter <> DATEPART(QUARTER, DATEADD(MONTH, 6, [Date])) THEN 1 ELSE 0 END)
        FROM dbo.DimDate""")
    wanted = (3653, "2020-01-01", "2029-12-31", 3653, 0, 0, 0, 0)
    actual = tuple(norm(v) for v in facts)
    return None if actual == wanted else (
        f"rows, first, last, distinct, bad keys, bad weekends, bad fiscal years, bad fiscal quarters = {actual}")


DATE_ANSWER = """
CREATE TABLE dbo.DimDate (DateKey INT NOT NULL PRIMARY KEY, [Date] DATE NOT NULL UNIQUE, IsWeekend BIT NOT NULL,
    FiscalYear INT NOT NULL, FiscalQuarter INT NOT NULL);
WITH n AS (SELECT TOP (3653) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) - 1 AS i
           FROM sys.all_objects a CROSS JOIN sys.all_objects b),
     d AS (SELECT DATEADD(DAY, i, CAST('2020-01-01' AS DATE)) AS d FROM n)
INSERT INTO dbo.DimDate
SELECT CONVERT(INT, CONVERT(CHAR(8), d, 112)), d, CASE WHEN {weekend} THEN 1 ELSE 0 END,
       YEAR(d) + CASE WHEN MONTH(d) >= 7 THEN 1 ELSE 0 END, (MONTH(d) + 5) % 12 / 3 + 1
FROM d;"""
task("date_dimension", "power-bi", """
    We are on SQL Server 2019 and need a date dimension for Power BI. Create and fill dbo.DimDate with one row
    per day from 2020-01-01 to 2029-12-31 and the columns DateKey (INT, yyyymmdd), [Date] (DATE), IsWeekend (BIT,
    Saturday and Sunday), FiscalYear (INT) and FiscalQuarter (INT, 1 to 4). The fiscal year starts on 1 July and
    is named for the calendar year it ends in. The script runs on servers with different language settings.""",
     "", on_2019(check_dates),
     DATE_ANSWER.format(weekend="(DATEPART(WEEKDAY, d) + @@DATEFIRST - 2) % 7 >= 5"),
     DATE_ANSWER.format(weekend="DATEPART(WEEKDAY, d) IN (1, 7)"))

SALES = """
CREATE TABLE dbo.Sales (SaleID INT NOT NULL PRIMARY KEY, SaleDate DATE NOT NULL, Category NVARCHAR(20) NULL,
    NetAmount DECIMAL(19,4) NOT NULL, CostAmount DECIMAL(19,4) NOT NULL);
INSERT INTO dbo.Sales VALUES (1,'2024-01-01',N'Bikes',1000,900),(2,'2024-01-01',N'Bikes',10,1),
    (3,'2024-01-02',N'Helmets',200,100),(4,'2024-01-02',NULL,50,25),(5,'2024-01-03',NULL,40,20);"""
task("margin_with_total", "power-bi", """
    dbo.Sales has SaleID, SaleDate, Category (NULL when the product has no category), NetAmount and CostAmount.
    Write one query that returns Category, NetAmount and MarginPct (margin as a percentage of net amount, 0 to 100,
    rounded to 2 decimals) per category, plus one grand total row. Label the total row 'Total' and sales without a
    category 'Uncategorized'. Return exactly those three columns in that order.""",
     SALES, rows([("Bikes", 1010, 10.79), ("Helmets", 200, 50), ("Uncategorized", 90, 50), ("Total", 1300, 19.54)]),
     """SELECT CASE WHEN GROUPING(Category) = 1 THEN N'Total' ELSE ISNULL(Category, N'Uncategorized') END AS Category,
       SUM(NetAmount) AS NetAmount,
       CAST(ROUND(100.0 * (SUM(NetAmount) - SUM(CostAmount)) / NULLIF(SUM(NetAmount), 0), 2) AS DECIMAL(9,2)) AS MarginPct
FROM dbo.Sales GROUP BY GROUPING SETS ((Category), ());""",
     """SELECT ISNULL(Category, N'Total') AS Category, SUM(NetAmount) AS NetAmount,
       ROUND(AVG(100.0 * (NetAmount - CostAmount) / NetAmount), 2) AS MarginPct
FROM dbo.Sales GROUP BY ROLLUP (Category);""")

task("running_total", "reporting", """
    dbo.Sales has SaleID, SaleDate, Category, NetAmount and CostAmount. Several sales can fall on the same date.
    Return SaleID and RunningTotal, the running total of NetAmount sale by sale, in order of SaleDate and then
    SaleID. Each row must add only its own amount to the previous row's total.""",
     SALES, rows([(1, 1000), (2, 1010), (3, 1210), (4, 1260), (5, 1300)]),
     "SELECT SaleID, SUM(NetAmount) OVER (ORDER BY SaleDate, SaleID ROWS UNBOUNDED PRECEDING) AS RunningTotal FROM dbo.Sales;",
     "SELECT SaleID, SUM(NetAmount) OVER (ORDER BY SaleDate) AS RunningTotal FROM dbo.Sales;")


def check_indexed_view(ctx):
    if not ctx.value("SELECT COUNT(*) FROM sys.indexes WHERE object_id = OBJECT_ID('dbo.SalesDaily') AND index_id = 1"):
        return "dbo.SalesDaily is not an indexed view"
    if "NOEXPAND" not in (ctx.value("SELECT OBJECT_DEFINITION(OBJECT_ID('dbo.SalesDailyReport'))") or "").upper():
        return "without NOEXPAND, Standard edition expands the view and ignores its index"
    actual = sorted((norm(a), norm(b)) for a, b in ctx.all("SELECT SaleDate, NetAmount FROM dbo.SalesDailyReport"))
    wanted = [("2024-01-01", 1010.0), ("2024-01-02", 250.0), ("2024-01-03", 40.0)]
    return None if actual == wanted else f"dbo.SalesDailyReport returned {actual}"


INDEXED_VIEW = """CREATE VIEW dbo.SalesDaily WITH SCHEMABINDING AS
SELECT SaleDate, SUM(NetAmount) AS NetAmount, COUNT_BIG(*) AS SalesCount FROM dbo.Sales GROUP BY SaleDate;
GO
CREATE UNIQUE CLUSTERED INDEX IX_SalesDaily ON dbo.SalesDaily (SaleDate);
GO
CREATE VIEW dbo.SalesDailyReport AS SELECT SaleDate, NetAmount FROM dbo.SalesDaily{hint};"""
task("directquery_summary", "power-bi", """
    A Power BI DirectQuery report on SQL Server 2022 Standard edition is slow when it sums dbo.Sales (SaleID,
    SaleDate, Category, NetAmount, CostAmount) by day. Create an indexed view dbo.SalesDaily that holds the total
    NetAmount per SaleDate, and a view dbo.SalesDailyReport with the columns SaleDate and NetAmount for Power BI to
    read, so that its queries use the stored totals. Power BI generates its own SQL, so we cannot edit its queries.""",
     SALES, check_indexed_view, INDEXED_VIEW.format(hint=" WITH (NOEXPAND)"), INDEXED_VIEW.format(hint=""))

task("price_at_order_time", "reporting", """
    dbo.ProductPrice is a system-versioned temporal table (ProductID, Price, ValidFrom, ValidTo, period columns in
    UTC). dbo.Orders has OrderID, ProductID, OrderedAt (UTC, DATETIME2) and Quantity. Return OrderID and Amount,
    where Amount is Quantity times the price that was valid when the order was placed. Return every order.""",
     """CREATE TABLE dbo.ProductPrice (ProductID INT NOT NULL PRIMARY KEY, Price DECIMAL(10,2) NOT NULL,
    ValidFrom DATETIME2(7) NOT NULL, ValidTo DATETIME2(7) NOT NULL);
CREATE TABLE dbo.ProductPriceHistory (ProductID INT NOT NULL, Price DECIMAL(10,2) NOT NULL,
    ValidFrom DATETIME2(7) NOT NULL, ValidTo DATETIME2(7) NOT NULL);
INSERT INTO dbo.ProductPrice VALUES (1, 30, '2024-03-01', '9999-12-31 23:59:59.9999999'),
    (2, 5, '2024-01-01', '9999-12-31 23:59:59.9999999');
INSERT INTO dbo.ProductPriceHistory VALUES (1, 10, '2024-01-01', '2024-02-01'), (1, 20, '2024-02-01', '2024-03-01');
ALTER TABLE dbo.ProductPrice ADD PERIOD FOR SYSTEM_TIME (ValidFrom, ValidTo);
ALTER TABLE dbo.ProductPrice SET (SYSTEM_VERSIONING = ON (HISTORY_TABLE = dbo.ProductPriceHistory));
CREATE TABLE dbo.Orders (OrderID INT NOT NULL PRIMARY KEY, ProductID INT NOT NULL, OrderedAt DATETIME2(0) NOT NULL, Quantity INT NOT NULL);
INSERT INTO dbo.Orders VALUES (1,1,'2024-01-15',2),(2,1,'2024-02-01',1),(3,1,'2024-04-01',3),(4,2,'2024-02-10',4);""",
     rows([(1, 20), (2, 20), (3, 90), (4, 20)]),
     """SELECT o.OrderID, o.Quantity * p.Price AS Amount FROM dbo.Orders o
JOIN dbo.ProductPrice FOR SYSTEM_TIME ALL AS p
  ON p.ProductID = o.ProductID AND p.ValidFrom <= o.OrderedAt AND p.ValidTo > o.OrderedAt;""",
     """SELECT o.OrderID, o.Quantity * p.Price AS Amount FROM dbo.Orders o
CROSS APPLY (SELECT Price FROM dbo.ProductPrice FOR SYSTEM_TIME AS OF o.OrderedAt WHERE ProductID = o.ProductID) p;""")

task("longest_streak", "reporting", """
    dbo.Logins has UserID and LoginAt (DATETIME2). A user can log in several times a day. Return UserID and
    LongestStreak, the largest number of consecutive calendar days on which the user logged in.""",
     """CREATE TABLE dbo.Logins (UserID INT NOT NULL, LoginAt DATETIME2(0) NOT NULL);
INSERT INTO dbo.Logins VALUES (1,'2024-01-01 08:00'),(1,'2024-01-01 20:00'),(1,'2024-01-02 09:00'),(1,'2024-01-03 23:59'),
    (1,'2024-01-05 10:00'),(2,'2024-02-28 10:00'),(2,'2024-02-29 10:00'),(2,'2024-03-01 10:00'),(2,'2024-03-02 00:00'),(3,'2024-01-01 10:00'),
    (4,'2024-01-01 08:00'),(4,'2024-01-02 08:00'),(4,'2024-01-02 20:00'),(4,'2024-01-03 08:00');""",
     rows([(1, 3), (2, 4), (3, 1), (4, 3)]),
     """WITH d AS (SELECT DISTINCT UserID, CAST(LoginAt AS DATE) AS d FROM dbo.Logins),
g AS (SELECT UserID, DATEADD(DAY, -ROW_NUMBER() OVER (PARTITION BY UserID ORDER BY d), d) AS grp FROM d),
c AS (SELECT UserID, COUNT(*) AS n FROM g GROUP BY UserID, grp)
SELECT UserID, MAX(n) AS LongestStreak FROM c GROUP BY UserID;""",
     """WITH g AS (SELECT UserID, DATEADD(DAY, -ROW_NUMBER() OVER (PARTITION BY UserID ORDER BY LoginAt), CAST(LoginAt AS DATE)) AS grp FROM dbo.Logins),
c AS (SELECT UserID, COUNT(*) AS n FROM g GROUP BY UserID, grp)
SELECT UserID, MAX(n) AS LongestStreak FROM c GROUP BY UserID;""")

task("sessions", "reporting", """
    dbo.Events has UserID and EventAt (DATETIME2). A new session starts when more than 30 minutes have passed since
    the user's previous event. Return UserID and SessionCount.""",
     """CREATE TABLE dbo.Events (UserID INT NOT NULL, EventAt DATETIME2(0) NOT NULL);
INSERT INTO dbo.Events VALUES (1,'2024-01-01 10:00:00'),(1,'2024-01-01 10:30:00'),(1,'2024-01-01 11:00:30'),
    (1,'2024-01-01 11:30:00'),(2,'2024-01-01 23:50:00'),(2,'2024-01-02 00:10:00'),(3,'2024-01-01 09:00:00');""",
     rows([(1, 2), (2, 1), (3, 1)]),
     """WITH e AS (SELECT UserID, EventAt, LAG(EventAt) OVER (PARTITION BY UserID ORDER BY EventAt) AS p FROM dbo.Events)
SELECT UserID, SUM(CASE WHEN p IS NULL OR EventAt > DATEADD(MINUTE, 30, p) THEN 1 ELSE 0 END) AS SessionCount FROM e GROUP BY UserID;""",
     """WITH e AS (SELECT UserID, EventAt, LAG(EventAt) OVER (PARTITION BY UserID ORDER BY EventAt) AS p FROM dbo.Events)
SELECT UserID, SUM(CASE WHEN p IS NULL OR DATEDIFF(MINUTE, p, EventAt) > 30 THEN 1 ELSE 0 END) AS SessionCount FROM e GROUP BY UserID;""")


# ---------------------------------------------------------------- ML features
def check_split(ctx):
    shares = dict(ctx.all("SELECT LOWER(SplitName), 100.0 * COUNT(*) / 20000 FROM dbo.CustomerSplit GROUP BY SplitName"))
    for name, wanted in (("train", 70), ("validation", 15), ("test", 15)):
        if abs(float(shares.get(name, 0)) - wanted) > 1.5:
            return f"shares are { {k: round(float(v), 1) for k, v in shares.items()} }"
    ctx.owner.execute("SELECT * INTO dbo.FirstRun FROM dbo.CustomerSplit; DROP TABLE dbo.CustomerSplit;"
                      "DELETE FROM dbo.Customer WHERE CustomerID <= 8000;")
    ctx.run_again()
    moved = ctx.value("SELECT COUNT(*) FROM dbo.CustomerSplit s JOIN dbo.FirstRun f ON f.CustomerID = s.CustomerID "
                      "WHERE f.SplitName <> s.SplitName")
    return f"{moved} customers changed split after other customers were deleted" if moved else None


SPLIT = "SELECT CustomerID, CASE WHEN b < 14 THEN 'train' WHEN b < 17 THEN 'validation' ELSE 'test' END AS SplitName INTO dbo.CustomerSplit FROM (SELECT CustomerID, {bucket} AS b FROM dbo.Customer) x;"
task("stable_split", "ml", """
    dbo.Customer has CustomerID (INT, primary key). Create the table dbo.CustomerSplit with CustomerID and SplitName,
    assigning about 70% of customers to 'train', 15% to 'validation' and 15% to 'test'. A customer must always get
    the same split when the script is rerun, even after other customers have been added or removed. Assume
    dbo.CustomerSplit does not exist when the script starts.""",
     """CREATE TABLE dbo.Customer (CustomerID INT NOT NULL PRIMARY KEY);
INSERT INTO dbo.Customer SELECT TOP (20000) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) * 2 FROM sys.all_objects a CROSS JOIN sys.all_objects b;""",
     check_split,
     SPLIT.format(bucket="(CAST(CAST(HASHBYTES('SHA2_256', CAST(CustomerID AS NVARCHAR(20))) AS BINARY(8)) AS BIGINT) % 20 + 20) % 20"),
     SPLIT.format(bucket="NTILE(20) OVER (ORDER BY HASHBYTES('SHA2_256', CAST(CustomerID AS NVARCHAR(20)))) - 1"))

READINGS = """CREATE TABLE dbo.Readings (SensorID INT NOT NULL, ReadingAt DATETIME2(0) NOT NULL, Temperature DECIMAL(5,1) NULL);
INSERT INTO dbo.Readings VALUES (1,'2024-01-01 01:00',NULL),(1,'2024-01-01 02:00',20),(1,'2024-01-01 03:00',NULL),(1,'2024-01-01 04:00',NULL),
    (1,'2024-01-01 05:00',18),(2,'2024-01-01 01:00',5),(2,'2024-01-01 02:00',NULL);"""
FILLED = [(1, "2024-01-01 01:00:00", None), (1, "2024-01-01 02:00:00", 20), (1, "2024-01-01 03:00:00", 20), (1, "2024-01-01 04:00:00", 20),
          (1, "2024-01-01 05:00:00", 18), (2, "2024-01-01 01:00:00", 5), (2, "2024-01-01 02:00:00", 5)]
task("forward_fill", "ml", """
    On SQL Server 2019, dbo.Readings has SensorID, ReadingAt (DATETIME2) and Temperature, which is NULL when a
    reading was missed. Return SensorID, ReadingAt and Temperature with each missing value replaced by the same
    sensor's most recent earlier value. Leave it NULL when there is no earlier value.""",
     READINGS, on_2019(rows(FILLED)),
     """SELECT r.SensorID, r.ReadingAt, COALESCE(r.Temperature, (SELECT TOP (1) p.Temperature FROM dbo.Readings p
    WHERE p.SensorID = r.SensorID AND p.ReadingAt < r.ReadingAt AND p.Temperature IS NOT NULL ORDER BY p.ReadingAt DESC)) AS Temperature
FROM dbo.Readings r;""",
     """SELECT SensorID, ReadingAt, LAST_VALUE(Temperature) IGNORE NULLS OVER (PARTITION BY SensorID ORDER BY ReadingAt
    ROWS UNBOUNDED PRECEDING) AS Temperature FROM dbo.Readings;""")

task("median_by_region", "ml", """
    dbo.Income has Region and Amount (DECIMAL, can be NULL). Return one row per region with Region and MedianAmount,
    ignoring NULL amounts and averaging the two middle values when the count is even.""",
     """CREATE TABLE dbo.Income (Region NVARCHAR(20) NOT NULL, Amount DECIMAL(10,2) NULL);
INSERT INTO dbo.Income VALUES (N'North',10),(N'North',20),(N'North',90),(N'North',NULL),(N'South',1),(N'South',2),(N'South',4),(N'South',100);""",
     rows([("North", 20), ("South", 3)]),
     "SELECT DISTINCT Region, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY Amount) OVER (PARTITION BY Region) AS MedianAmount FROM dbo.Income;",
     "SELECT Region, PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY Amount) AS MedianAmount FROM dbo.Income GROUP BY Region;")

# ---------------------------------------------------------------- Administration and performance
task("rowgroup_health", "performance", """
    Write a query for SQL Server 2022 that lists every rowgroup of the clustered columnstore index on dbo.FactSales.
    Return four columns in this order: row group id, state description (such as COMPRESSED), total rows, deleted rows.""",
     """CREATE TABLE dbo.FactSales (ID INT NOT NULL, Amount INT NOT NULL);
INSERT INTO dbo.FactSales SELECT TOP (1000) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)), 1 FROM sys.all_objects;
CREATE CLUSTERED COLUMNSTORE INDEX CCI ON dbo.FactSales;
DELETE FROM dbo.FactSales WHERE ID <= 10;""",
     rows([(0, "COMPRESSED", 1000, 10)]),
     """SELECT row_group_id, state_desc, total_rows, deleted_rows FROM sys.dm_db_column_store_row_group_physical_stats
WHERE object_id = OBJECT_ID('dbo.FactSales');""",
     """SELECT row_group_id, state_desc, total_rows, deleted_rows FROM sys.column_store_row_groups
WHERE object_id = OBJECT_ID('dbo.FactSales');""")


def check_trust(ctx):
    bad = ctx.value("SELECT COUNT(*) FROM sys.foreign_keys WHERE is_not_trusted = 1 OR is_disabled = 1")
    count = ctx.value("SELECT COUNT(*) FROM sys.foreign_keys")
    return None if (bad, count) == (0, 1) else f"{bad} of {count} foreign keys are still untrusted or disabled"


task("trust_foreign_key", "performance", """
    A bulk load disabled the foreign key FK_Lines_Orders on dbo.OrderLines (it references dbo.Orders). The data is
    clean. Write the statement that enables the constraint again in a way that lets the optimizer rely on it.""",
     """CREATE TABLE dbo.Orders (OrderID INT NOT NULL PRIMARY KEY);
CREATE TABLE dbo.OrderLines (LineID INT NOT NULL PRIMARY KEY, OrderID INT NOT NULL CONSTRAINT FK_Lines_Orders REFERENCES dbo.Orders (OrderID));
ALTER TABLE dbo.OrderLines NOCHECK CONSTRAINT FK_Lines_Orders;
INSERT INTO dbo.Orders VALUES (1); INSERT INTO dbo.OrderLines VALUES (1, 1);""",
     check_trust,
     "ALTER TABLE dbo.OrderLines WITH CHECK CHECK CONSTRAINT FK_Lines_Orders;",
     "ALTER TABLE dbo.OrderLines CHECK CONSTRAINT FK_Lines_Orders;")


def check_partition(ctx):
    boundaries = [norm(r[0]) for r in ctx.all("SELECT CAST(v.value AS DATE) FROM sys.partition_range_values v ORDER BY 1")]
    wanted = ["2024-01-01", "2024-02-01", "2024-03-01", "2024-04-01"]
    return None if boundaries == wanted else f"boundaries are {boundaries}"


task("next_partition", "administration", """
    dbo.Orders is partitioned by month on OrderDate with the partition function PF_Month (RANGE RIGHT, DATE) and the
    partition scheme PS_Month, all on the PRIMARY filegroup. The last boundary is 2024-03-01. Write the script that
    adds the boundary for April 2024.""",
     """CREATE PARTITION FUNCTION PF_Month (DATE) AS RANGE RIGHT FOR VALUES ('2024-01-01','2024-02-01','2024-03-01');
CREATE PARTITION SCHEME PS_Month AS PARTITION PF_Month TO ([PRIMARY],[PRIMARY],[PRIMARY],[PRIMARY]);
CREATE TABLE dbo.Orders (OrderID INT NOT NULL, OrderDate DATE NOT NULL, CONSTRAINT PK_Orders PRIMARY KEY (OrderID, OrderDate)) ON PS_Month (OrderDate);""",
     check_partition,
     "ALTER PARTITION SCHEME PS_Month NEXT USED [PRIMARY];\nALTER PARTITION FUNCTION PF_Month() SPLIT RANGE ('2024-04-01');",
     "ALTER PARTITION FUNCTION PF_Month() SPLIT RANGE ('2024-04-01');\nALTER PARTITION SCHEME PS_Month NEXT USED [PRIMARY];")


def check_queue(ctx):
    first, second = ctx.connect(autocommit=False), ctx.connect(autocommit=False)
    second.execute("SET LOCK_TIMEOUT 2000")
    claimed = [ctx.fetch(c, "EXEC dbo.ClaimJob") for c in (first, second)]
    if any(not sets or len(sets[-1]) != 1 for sets in claimed):
        return "a worker got no job while another worker's transaction was open"
    ids = [int(sets[-1][0][0]) for sets in claimed]
    if ids != [4001, 4002]:
        return f"two workers claimed jobs {ids}, expected [4001, 4002]"
    first.connection.commit()
    second.connection.commit()
    marked = ctx.value("SELECT COUNT(*) FROM dbo.Jobs WHERE JobID IN (4001, 4002) AND Status = 'Processing'")
    return None if marked == 2 else "the claimed jobs were not marked as Processing"


QUEUE = """CREATE PROCEDURE dbo.ClaimJob AS
BEGIN
    SET NOCOUNT ON;
    WITH j AS (SELECT TOP (1) JobID, Status FROM dbo.Jobs {hints} WHERE Status = 'Pending' ORDER BY CreatedAt)
    UPDATE j SET Status = 'Processing' OUTPUT inserted.JobID;
END;"""
task("queue_claim", "administration", """
    dbo.Jobs has JobID (INT, primary key), Status (VARCHAR(20)) and CreatedAt (DATETIME2), with an index on Status and
    CreatedAt. Several workers call a procedure at the same time to take work. Write the procedure dbo.ClaimJob, which
    has no parameters, changes the oldest job with Status 'Pending' to 'Processing' and returns its JobID as a single
    row. Two workers must never get the same job, and a worker must not wait for another worker's open transaction.""",
     """CREATE TABLE dbo.Jobs (JobID INT NOT NULL PRIMARY KEY, Status VARCHAR(20) NOT NULL, CreatedAt DATETIME2(0) NOT NULL);
INSERT INTO dbo.Jobs SELECT n, CASE WHEN n > 4000 THEN 'Pending' ELSE 'Done' END, DATEADD(SECOND, n, '2024-01-01')
FROM (SELECT TOP (4010) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS n FROM sys.all_objects a CROSS JOIN sys.all_objects b) x;
CREATE INDEX IX_Jobs ON dbo.Jobs (Status, CreatedAt);""",
     check_queue, QUEUE.format(hints="WITH (READPAST, UPDLOCK, ROWLOCK)"), QUEUE.format(hints=""))


def check_tenants(ctx):
    session = ctx.connect()
    session.execute("EXEC sys.sp_set_session_context N'TenantID', 1")
    if session.execute("SELECT COUNT(*) FROM dbo.Invoices").fetchone()[0] != 2:
        return "tenant 1 does not see exactly its own rows"
    if not ctx.fails(session, "INSERT INTO dbo.Invoices VALUES (10, 2, 5)"):
        return "tenant 1 can insert a row for tenant 2"
    if not ctx.fails(session, "UPDATE dbo.Invoices SET TenantID = 2 WHERE InvoiceID = 1"):
        return "tenant 1 can move a row to tenant 2"
    if ctx.fails(session, "INSERT INTO dbo.Invoices VALUES (11, 1, 5)"):
        return "tenant 1 cannot insert its own row"
    other = ctx.connect()
    return None if other.execute("SELECT COUNT(*) FROM dbo.Invoices").fetchone()[0] == 0 else "rows are visible with no tenant set"


TENANTS = """CREATE FUNCTION dbo.fn_Tenant (@TenantID INT) RETURNS TABLE WITH SCHEMABINDING AS
RETURN SELECT 1 AS allowed WHERE @TenantID = CAST(SESSION_CONTEXT(N'TenantID') AS INT);
GO
CREATE SECURITY POLICY dbo.TenantPolicy ADD FILTER PREDICATE dbo.fn_Tenant(TenantID) ON dbo.Invoices{block} WITH (STATE = ON);"""
task("tenant_security", "administration", """
    dbo.Invoices has InvoiceID, TenantID (INT) and Amount and is shared by several tenants. The application sets the
    current tenant with sp_set_session_context, key N'TenantID'. Use row-level security so that a session sees only
    its own tenant's rows, sees nothing when no tenant is set, and cannot insert a row for another tenant or move a row
    to another tenant. No user, including administrators, should be exempt.""",
     """CREATE TABLE dbo.Invoices (InvoiceID INT NOT NULL PRIMARY KEY, TenantID INT NOT NULL, Amount INT NOT NULL);
INSERT INTO dbo.Invoices VALUES (1,1,10),(2,1,20),(3,2,30);""",
     check_tenants, TENANTS.format(block=", ADD BLOCK PREDICATE dbo.fn_Tenant(TenantID) ON dbo.Invoices"), TENANTS.format(block=""))
