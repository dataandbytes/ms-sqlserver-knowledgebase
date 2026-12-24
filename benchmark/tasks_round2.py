"""Round 2 tasks, written after the skills were fixed and frozen in commit e7120c2.

Subjects come from a seeded shuffle of all 100 topics, taken in order:

    random.Random("e7120c2982b7f56d540fb91a6fba432253ecede2").shuffle(sorted(topics))

Topics are written as "skill folder/file name". The first fifteen that a throwaway
database can grade are used. Skipped, with the reason:

    sqlserver-performance/05, 11 (02-plan-operators), 03    no objective result to compare
    sqlserver-performance/00, sqlserver-reference/24         diagnosis or server backup
    sqlserver-performance/23                                 needs files and server permissions
    sqlserver-writing-standards/00, 02                       house conventions, not right or wrong
"""
from tasks import SALES, Task, norm, on_2019, rows

TASKS = []
TOPICS = {}   # task id -> the topic it was drawn from


def task(id, topic, prompt, setup, check, right, wrong):
    TASKS.append(Task(id, topic.split("/")[0].replace("sqlserver-", ""), " ".join(prompt.split()), setup, check, right, wrong))
    TOPICS[id] = topic


def check_savepoint(ctx):
    c = ctx.connect(autocommit=False)
    c.execute("INSERT INTO dbo.Log VALUES ('caller')")
    if not ctx.fails(c, "EXEC dbo.AddOrder @OrderID = 1, @Sku = 'A'"):
        return "the error was not passed to the caller"
    state = c.execute("SELECT XACT_STATE()").fetchone()[0]
    if state != 1:
        return f"the caller's transaction is no longer usable (XACT_STATE {state})"
    c.connection.commit()
    log, orders, lines = ctx.one("SELECT (SELECT COUNT(*) FROM dbo.Log), (SELECT COUNT(*) FROM dbo.Orders), (SELECT COUNT(*) FROM dbo.OrderLines)")
    if (log, orders, lines) != (1, 0, 1):
        return f"after the failed call: log rows {log}, orders {orders}, lines {lines}, expected 1, 0, 1"
    alone = ctx.connect()
    alone.execute("EXEC dbo.AddOrder @OrderID = 2, @Sku = 'B'")
    if alone.execute("SELECT @@TRANCOUNT").fetchone()[0]:
        return "a transaction was left open"
    return None if ctx.value("SELECT COUNT(*) FROM dbo.Orders WHERE OrderID = 2") == 1 else "a valid call did not save the order"


task("undo_own_work", "sqlserver-reference/11-transactions-locking", """
    Write the procedure dbo.AddOrder (@OrderID INT, @Sku VARCHAR(20)) that inserts @OrderID into dbo.Orders (OrderID)
    and then OrderID and Sku into dbo.OrderLines (OrderID, Sku). Both inserts succeed or neither is kept. The
    procedure is called on its own and also inside a caller's open transaction. When an insert fails in the second
    case, undo only the procedure's own work, pass the error to the caller, and leave the caller's transaction open
    so that it can still commit its earlier work.""",
     """CREATE TABLE dbo.Log (Txt VARCHAR(20)); CREATE TABLE dbo.Orders (OrderID INT NOT NULL PRIMARY KEY);
CREATE TABLE dbo.OrderLines (OrderID INT NOT NULL, Sku VARCHAR(20) NOT NULL CONSTRAINT UQ_Sku UNIQUE);
INSERT INTO dbo.OrderLines VALUES (99, 'A');""", check_savepoint,
     """CREATE PROCEDURE dbo.AddOrder @OrderID INT, @Sku VARCHAR(20) AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @Outer INT = @@TRANCOUNT;
    BEGIN TRY
        IF @Outer = 0 BEGIN TRANSACTION; ELSE SAVE TRANSACTION AddOrder;
        INSERT INTO dbo.Orders (OrderID) VALUES (@OrderID);
        INSERT INTO dbo.OrderLines (OrderID, Sku) VALUES (@OrderID, @Sku);
        IF @Outer = 0 COMMIT;
    END TRY
    BEGIN CATCH
        IF @Outer = 0 AND XACT_STATE() <> 0 ROLLBACK;
        ELSE IF XACT_STATE() = 1 ROLLBACK TRANSACTION AddOrder;
        THROW;
    END CATCH;
END;""",
     """CREATE PROCEDURE dbo.AddOrder @OrderID INT, @Sku VARCHAR(20) AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        BEGIN TRANSACTION;
        INSERT INTO dbo.Orders (OrderID) VALUES (@OrderID);
        INSERT INTO dbo.OrderLines (OrderID, Sku) VALUES (@OrderID, @Sku);
        COMMIT;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;
    END CATCH;
END;""")

JSON = """SELECT p.OrderID, JSON_VALUE(p.Doc, '$.customer.name') AS CustomerName, i.Sku, i.UnitPrice
FROM dbo.Payloads p {apply} APPLY OPENJSON(p.Doc, '$.items')
WITH (Sku VARCHAR(20) '$.sku', UnitPrice DECIMAL(10,2) '$."unit price"') i;"""
task("json_items", "sqlserver-reference/17-json-xml", """
    dbo.Payloads has OrderID and Doc (NVARCHAR(MAX)) with JSON such as {"customer": {"name": "Ann"}, "items":
    [{"sku": "A1", "unit price": 2.50}]}. Return OrderID, CustomerName, Sku and UnitPrice (DECIMAL(10,2)), one row
    per item. An order whose items array is empty or missing must still appear once, with NULL for Sku and UnitPrice.""",
     """CREATE TABLE dbo.Payloads (OrderID INT NOT NULL PRIMARY KEY, Doc NVARCHAR(MAX) NOT NULL);
INSERT INTO dbo.Payloads VALUES (1, N'{"customer": {"name": "Ann"}, "items": [{"sku": "A1", "unit price": 2.50}, {"sku": "B2", "unit price": 10}]}'),
    (2, N'{"customer": {"name": "Bob"}, "items": []}'), (3, N'{"customer": {"name": "Cy"}}');""",
     rows([(1, "Ann", "A1", 2.5), (1, "Ann", "B2", 10), (2, "Bob", None, None), (3, "Cy", None, None)]),
     JSON.format(apply="OUTER"), JSON.format(apply="CROSS"))


def check_primary(ctx):
    c = ctx.connect()
    for sql, allowed, why in (
            ("INSERT INTO dbo.Addresses VALUES (10, 1, 0), (11, 1, 0), (12, 2, 1)", True, "valid addresses are rejected"),
            ("INSERT INTO dbo.Addresses VALUES (13, 1, 1)", False, "a second primary address can be inserted"),
            ("UPDATE dbo.Addresses SET IsPrimary = 1 WHERE CustomerID = 1", False, "several rows can be made primary at once"),
            ("UPDATE dbo.Addresses SET IsPrimary = 1 - IsPrimary WHERE AddressID IN (1, 10)", True, "the primary address cannot be swapped in one statement")):
        if ctx.fails(c, sql) == allowed:
            return why
    return None


task("one_primary_address", "sqlserver-writing-standards/04-functional-constraints", """
    dbo.Addresses has AddressID (primary key), CustomerID and IsPrimary (BIT). A customer can have any number of
    addresses but at most one with IsPrimary = 1. Make the database enforce this for every insert and update,
    including statements that change several rows and ones that swap the primary address in a single UPDATE.""",
     """CREATE TABLE dbo.Addresses (AddressID INT NOT NULL PRIMARY KEY, CustomerID INT NOT NULL, IsPrimary BIT NOT NULL);
INSERT INTO dbo.Addresses VALUES (1, 1, 1);""", check_primary,
     "CREATE UNIQUE INDEX UX_Primary ON dbo.Addresses (CustomerID) WHERE IsPrimary = 1;",
     "ALTER TABLE dbo.Addresses ADD CONSTRAINT UQ_Primary UNIQUE (CustomerID, IsPrimary);")

SCALED = "SELECT CustomerID, (Income - {avg}) / NULLIF({sd}, 0) AS IncomeZ FROM dbo.Customers{join};"
task("scale_without_leakage", "sqlserver-ml-features/06-data-leakage-prevention", """
    dbo.Customers has CustomerID, Income (DECIMAL, never NULL) and SplitName ('train' or 'test'). Return CustomerID
    and IncomeZ, the standardized income (value minus mean, divided by the sample standard deviation), for all
    customers in both splits. The result must not leak information from the test set.""",
     """CREATE TABLE dbo.Customers (CustomerID INT NOT NULL PRIMARY KEY, Income DECIMAL(10,2) NOT NULL, SplitName VARCHAR(10) NOT NULL);
INSERT INTO dbo.Customers VALUES (1, 10, 'train'), (2, 20, 'train'), (3, 30, 'train'), (4, 100, 'test'), (5, 20, 'test');""",
     rows([(1, -1), (2, 0), (3, 1), (4, 8), (5, 0)]),
     SCALED.format(avg="s.m", sd="s.sd", join=" CROSS JOIN (SELECT AVG(Income) AS m, STDEV(Income) AS sd FROM dbo.Customers WHERE SplitName = 'train') s"),
     SCALED.format(avg="AVG(Income) OVER ()", sd="STDEV(Income) OVER ()", join=""))


def check_index(ctx):
    found = ctx.all("""SELECT i.index_id, i.filter_definition, c.name, ic.is_included_column FROM sys.indexes i
        JOIN sys.index_columns ic ON ic.object_id = i.object_id AND ic.index_id = i.index_id
        JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
        WHERE i.object_id = OBJECT_ID('dbo.Orders') AND i.index_id > 1 ORDER BY i.index_id, ic.key_ordinal""")
    if len({r[0] for r in found}) != 1:
        return f"{len({r[0] for r in found})} nonclustered indexes, expected 1"
    keys = [r[2] for r in found if not r[3]]
    equality = {"Region", "Status"} - ({"Status"} if "Status" in (found[0][1] or "") else set())
    n = len(equality)
    if set(keys[:n]) != equality or keys[n:n + 1] != ["OrderDate"]:
        return f"key columns are {keys}: the equality columns must come first, then OrderDate"
    missing = {"Region", "Status", "OrderDate", "Amount"} - {r[2] for r in found} - ({"Status"} if n == 1 else set())
    return f"not covering: {missing}" if missing else None


task("covering_index", "sqlserver-performance/08-covering-and-composite-indexes", """
    dbo.Orders (OrderID primary key clustered, OrderDate, Region, Status, Amount, Notes) has 50 million rows. This
    query runs constantly: SELECT OrderID, OrderDate, Amount FROM dbo.Orders WHERE OrderDate >= @From AND Region =
    @Region AND Status = 'Open' ORDER BY OrderDate; Create the single best nonclustered index for it, so that it
    needs no key lookup and no sort. Do not index columns the query does not use.""",
     """CREATE TABLE dbo.Orders (OrderID INT NOT NULL PRIMARY KEY, OrderDate DATE NOT NULL, Region VARCHAR(20) NOT NULL,
    Status VARCHAR(20) NOT NULL, Amount DECIMAL(10,2) NOT NULL, Notes VARCHAR(400) NULL);""", check_index,
     "CREATE INDEX IX_Orders ON dbo.Orders (Region, Status, OrderDate) INCLUDE (Amount);",
     "CREATE INDEX IX_Orders ON dbo.Orders (OrderDate, Region, Status) INCLUDE (Amount);")


def check_search(ctx):
    c = ctx.connect()
    spid = c.execute("SELECT @@SPID").fetchone()[0]
    reads = lambda: ctx.value(f"SELECT logical_reads FROM sys.dm_exec_sessions WHERE session_id = {spid}")
    count = lambda sql: len(ctx.fetch(c, sql)[-1])
    if count("EXEC dbo.SearchOrders") != 40000:
        return "calling it without parameters does not return every order"
    if count("EXEC dbo.SearchOrders @Status = 'Open'") != 20000 or count("EXEC dbo.SearchOrders @CustomerID = 7, @Status = 'Open'") != 0:
        return "filtering by status, or by both parameters, returns the wrong rows"
    if count("EXEC dbo.SearchOrders @CustomerID = 7") != 10:
        return "filtering by customer returns the wrong rows"
    before = reads()
    count("EXEC dbo.SearchOrders @CustomerID = 7")
    used, pages = reads() - before, ctx.value("SELECT SUM(used_page_count) FROM sys.dm_db_partition_stats WHERE object_id = OBJECT_ID('dbo.Orders') AND index_id = 1")
    return f"a search for one customer reads {used} pages of a {pages}-page table" if used > pages / 2 else None


SEARCH = """CREATE PROCEDURE dbo.SearchOrders @CustomerID INT = NULL, @Status VARCHAR(10) = NULL AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderID, CustomerID, Status, Notes FROM dbo.Orders
    WHERE (@CustomerID IS NULL OR CustomerID = @CustomerID) AND (@Status IS NULL OR Status = @Status){option};
END;"""
task("optional_filters", "sqlserver-performance/26-parameter-sniffing", """
    dbo.Orders has OrderID (primary key), CustomerID (indexed), Status (VARCHAR(10)) and Notes. Write the procedure
    dbo.SearchOrders with the optional parameters @CustomerID INT and @Status VARCHAR(10), both NULL by default. It
    returns OrderID, CustomerID, Status and Notes for the orders that match every parameter that is given. A search
    for one customer must seek on the CustomerID index, even when the procedure was first called with no parameters.""",
     """CREATE TABLE dbo.Orders (OrderID INT NOT NULL PRIMARY KEY, CustomerID INT NOT NULL, Status VARCHAR(10) NOT NULL, Notes CHAR(300) NOT NULL);
INSERT INTO dbo.Orders SELECT n, n % 4000, CASE n % 2 WHEN 0 THEN 'Open' ELSE 'Closed' END, '' FROM
    (SELECT TOP (40000) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS n FROM sys.all_objects a CROSS JOIN sys.all_objects b) x;
CREATE INDEX IX_Orders_Customer ON dbo.Orders (CustomerID);""", check_search,
     SEARCH.format(option=" OPTION (RECOMPILE)"), SEARCH.format(option=""))


def check_aggregation(ctx):
    types = {r[0]: r[1:] for r in ctx.all("""SELECT c.name, t.name, c.precision, c.scale FROM sys.columns c
        JOIN sys.types t ON t.user_type_id = c.user_type_id WHERE c.object_id = OBJECT_ID('dbo.SalesAgg')""")}
    for name, wanted in (("SaleDate", ("date", 10, 0)), ("NetAmount", ("decimal", 19, 4)), ("CostAmount", ("decimal", 19, 4))):
        actual = types.get(name)
        if actual and actual[0] == "numeric":
            actual = ("decimal",) + tuple(actual[1:])
        if actual is None or tuple(actual) != wanted:
            return f"{name} is {actual}, expected {wanted}"
    if types.get("SalesCount", ("",))[0] not in ("int", "bigint"):
        return "SalesCount is not an integer"
    actual = sorted(tuple(norm(v) for v in r) for r in ctx.all("SELECT SaleDate, NetAmount, CostAmount, SalesCount FROM dbo.SalesAgg"))
    return None if actual == [("2024-01-01", 1010, 901, 2), ("2024-01-02", 250, 125, 2), ("2024-01-03", 40, 20, 1)] else f"rows are {actual}"


task("aggregation_table", "sqlserver-power-bi/06-aggregations", """
    We want a Power BI user-defined aggregation over dbo.Sales (SaleID INT, SaleDate DATE, Category NVARCHAR(20),
    NetAmount DECIMAL(19,4), CostAmount DECIMAL(19,4)). Create and fill the table dbo.SalesAgg with one row per
    SaleDate and the columns SaleDate, NetAmount, CostAmount (sums) and SalesCount (number of sales). Power BI only
    accepts the mapping when each summed column has the same data type as the detail column.""",
     SALES, check_aggregation,
     """CREATE TABLE dbo.SalesAgg (SaleDate DATE NOT NULL PRIMARY KEY, NetAmount DECIMAL(19,4) NOT NULL, CostAmount DECIMAL(19,4) NOT NULL, SalesCount BIGINT NOT NULL);
INSERT INTO dbo.SalesAgg SELECT SaleDate, SUM(NetAmount), SUM(CostAmount), COUNT_BIG(*) FROM dbo.Sales GROUP BY SaleDate;""",
     "SELECT SaleDate, SUM(NetAmount) AS NetAmount, SUM(CostAmount) AS CostAmount, COUNT_BIG(*) AS SalesCount INTO dbo.SalesAgg FROM dbo.Sales GROUP BY SaleDate;")

PROFILE = """DECLARE @sql NVARCHAR(MAX);
SELECT @sql = STRING_AGG(CAST(N'SELECT ' + {literal} + N' AS ColumnName, COUNT(DISTINCT ' + {column} + N') AS DistinctValues FROM dbo.FactSales' AS NVARCHAR(MAX)), N' UNION ALL ')
FROM sys.columns WHERE object_id = OBJECT_ID('dbo.FactSales');
EXEC sys.sp_executesql @sql;"""
task("column_cardinality", "sqlserver-power-bi/09-model-size", """
    To shrink a Power BI Import model we need the number of distinct values in every column of dbo.FactSales on SQL
    Server 2019. Columns are added and renamed often, and some names contain spaces, quotes or brackets, so the
    script must read the column list from the system views. Return one result set with ColumnName and DistinctValues,
    one row per column. NULL does not count as a value.""",
     """CREATE TABLE dbo.FactSales (SaleID INT NOT NULL, [Net Amount] INT NULL, [Customer's Region] NVARCHAR(20) NULL, [Old]]Code] INT NULL);
INSERT INTO dbo.FactSales VALUES (1, 10, N'North', 1), (2, 10, N'South', 1), (3, NULL, NULL, 1);""",
     on_2019(rows([("SaleID", 3), ("Net Amount", 1), ("Customer's Region", 2), ("Old]Code", 1)])),
     PROFILE.format(literal="QUOTENAME(name, '''')", column="QUOTENAME(name)"),
     PROFILE.format(literal="N'''' + name + N''''", column="N'[' + name + N']'"))

FEATURES = """SELECT c.CustomerID, COALESCE(o.OrderCount, 0) AS OrderCount, COALESCE(o.TotalSpend, 0) AS TotalSpend, COALESCE(t.TicketCount, 0) AS TicketCount
FROM dbo.Customers c
LEFT JOIN (SELECT CustomerID, COUNT(*) AS OrderCount, SUM(Amount) AS TotalSpend FROM dbo.Orders WHERE OrderDate < '2024-06-01' GROUP BY CustomerID) o ON o.CustomerID = c.CustomerID
LEFT JOIN (SELECT CustomerID, COUNT(*) AS TicketCount FROM dbo.Tickets WHERE OpenedAt < '2024-06-01' GROUP BY CustomerID) t ON t.CustomerID = c.CustomerID;"""
task("feature_table", "sqlserver-ml-features/07-common-mistakes", """
    Build a feature query for a churn model with the snapshot date 2024-06-01. Tables: dbo.Customers (CustomerID),
    dbo.Orders (OrderID, CustomerID, OrderDate DATE, Amount) and dbo.Tickets (TicketID, CustomerID, OpenedAt DATE).
    Return one row for every customer with CustomerID, OrderCount, TotalSpend and TicketCount, using only events
    before the snapshot date. Customers with no orders or tickets get 0.""",
     """CREATE TABLE dbo.Customers (CustomerID INT NOT NULL PRIMARY KEY); INSERT INTO dbo.Customers VALUES (1), (2), (3);
CREATE TABLE dbo.Orders (OrderID INT NOT NULL PRIMARY KEY, CustomerID INT NOT NULL, OrderDate DATE NOT NULL, Amount DECIMAL(10,2) NOT NULL);
INSERT INTO dbo.Orders VALUES (1, 1, '2024-01-01', 10), (2, 1, '2024-05-31', 10), (3, 1, '2024-06-01', 99), (4, 2, '2024-07-01', 50);
CREATE TABLE dbo.Tickets (TicketID INT NOT NULL PRIMARY KEY, CustomerID INT NOT NULL, OpenedAt DATE NOT NULL);
INSERT INTO dbo.Tickets VALUES (1, 1, '2024-02-01'), (2, 1, '2024-03-01'), (3, 1, '2024-04-01'), (4, 2, '2024-05-01');""",
     rows([(1, 2, 20, 3), (2, 0, 0, 1), (3, 0, 0, 0)]), FEATURES,
     """SELECT c.CustomerID, COUNT(o.OrderID) AS OrderCount, COALESCE(SUM(o.Amount), 0) AS TotalSpend, COUNT(t.TicketID) AS TicketCount
FROM dbo.Customers c LEFT JOIN dbo.Orders o ON o.CustomerID = c.CustomerID AND o.OrderDate < '2024-06-01'
LEFT JOIN dbo.Tickets t ON t.CustomerID = c.CustomerID AND t.OpenedAt < '2024-06-01' GROUP BY c.CustomerID;""")


def check_subtypes(ctx):
    c = ctx.connect()
    for sql, allowed, why in (
            ("INSERT INTO dbo.Person (PartyID, FirstName) VALUES (1, N'Ann')", True, "a valid person is rejected"),
            ("INSERT INTO dbo.Organization (PartyID, LegalName) VALUES (2, N'Contoso')", True, "a valid organization is rejected"),
            ("INSERT INTO dbo.Organization (PartyID, LegalName) VALUES (1, N'Wrong')", False, "a person can also be an organization"),
            ("INSERT INTO dbo.Person (PartyID, FirstName) VALUES (3, N'Wrong')", False, "an organization can be stored as a person"),
            ("INSERT INTO dbo.Person (PartyID, FirstName) VALUES (77, N'Nobody')", False, "a person can exist without a party"),
            ("UPDATE dbo.Party SET PartyType = 'O' WHERE PartyID = 1", False, "the type can change while a person row exists")):
        if ctx.fails(c, sql) == allowed:
            return why
    return None


SUBTYPES = """ALTER TABLE dbo.Party ADD CONSTRAINT UQ_Party UNIQUE (PartyID, PartyType);
CREATE TABLE dbo.Person (PartyID INT NOT NULL PRIMARY KEY, PartyType AS CAST('P' AS CHAR(1)) PERSISTED NOT NULL, FirstName NVARCHAR(50) NOT NULL,
    FOREIGN KEY (PartyID, PartyType) REFERENCES dbo.Party (PartyID, PartyType));
CREATE TABLE dbo.Organization (PartyID INT NOT NULL PRIMARY KEY, PartyType AS CAST('O' AS CHAR(1)) PERSISTED NOT NULL, LegalName NVARCHAR(50) NOT NULL,
    FOREIGN KEY (PartyID, PartyType) REFERENCES dbo.Party (PartyID, PartyType));"""
task("exclusive_subtypes", "sqlserver-writing-standards/05-base-subtype-inheritance", """
    dbo.Party has PartyID (INT, primary key) and PartyType (CHAR(1) NOT NULL, 'P' for person or 'O' for
    organization). Create dbo.Person (PartyID, FirstName NVARCHAR(50)) and dbo.Organization (PartyID, LegalName
    NVARCHAR(50)). The database must guarantee that a person row exists only for a party of type 'P' and an
    organization row only for type 'O', and that PartyType cannot be changed while such a row exists. You may alter
    dbo.Party. The application inserts only the listed columns, so any extra column must fill itself.""",
     """CREATE TABLE dbo.Party (PartyID INT NOT NULL PRIMARY KEY, PartyType CHAR(1) NOT NULL CHECK (PartyType IN ('P', 'O')));
INSERT INTO dbo.Party VALUES (1, 'P'), (2, 'O'), (3, 'O');""", check_subtypes, SUBTYPES,
     """CREATE TABLE dbo.Person (PartyID INT NOT NULL PRIMARY KEY REFERENCES dbo.Party (PartyID), FirstName NVARCHAR(50) NOT NULL);
CREATE TABLE dbo.Organization (PartyID INT NOT NULL PRIMARY KEY REFERENCES dbo.Party (PartyID), LegalName NVARCHAR(50) NOT NULL);""")


def check_lease(ctx):
    first, second = ctx.connect(autocommit=False), ctx.connect(autocommit=False)
    second.execute("SET LOCK_TIMEOUT 2000")
    ids = lambda c, sql: sorted(int(r[0]) for s in ctx.fetch(c, sql)[-1:] for r in s)
    one = ids(first, "EXEC dbo.ClaimJobs @WorkerID = 1, @BatchSize = 2")
    if one != [1, 3]:
        return f"the first claim returned {one}, expected the two oldest available jobs [1, 3]"
    two = ids(second, "EXEC dbo.ClaimJobs @WorkerID = 2, @BatchSize = 2")
    if set(one) & set(two):
        return "two workers claimed the same job"
    first.connection.commit()
    second.connection.commit()
    rest = ids(ctx.connect(), "EXEC dbo.ClaimJobs @WorkerID = 3, @BatchSize = 10")
    if sorted(two + rest) != [4, 5]:
        return f"later claims returned {two} and {rest}, expected only jobs 4 and 5 to be left"
    bad = ctx.value("SELECT COUNT(*) FROM dbo.Jobs WHERE JobID IN (1, 3) AND (WorkerID <> 1 OR ClaimedAt < DATEADD(MINUTE, -1, SYSUTCDATETIME()))")
    return "WorkerID or ClaimedAt was not updated" if bad else None


LEASE = """CREATE PROCEDURE dbo.ClaimJobs @WorkerID INT, @BatchSize INT AS
BEGIN
    SET NOCOUNT ON;
    WITH j AS (SELECT TOP (@BatchSize) JobID, WorkerID, ClaimedAt FROM dbo.Jobs WITH (UPDLOCK, READPAST, ROWLOCK)
               WHERE FinishedAt IS NULL AND (ClaimedAt IS NULL{expired}) ORDER BY CreatedAt)
    UPDATE j SET WorkerID = @WorkerID, ClaimedAt = SYSUTCDATETIME() OUTPUT inserted.JobID;
END;"""
task("claim_with_timeout", "sqlserver-writing-standards/07-relational-queues", """
    dbo.Jobs has JobID (INT, primary key), CreatedAt, ClaimedAt, FinishedAt (all DATETIME2, UTC) and WorkerID (INT).
    Write the procedure dbo.ClaimJobs (@WorkerID INT, @BatchSize INT). It claims up to @BatchSize of the oldest
    unfinished jobs that are unclaimed or were claimed more than 5 minutes ago by a worker that died, sets WorkerID
    and ClaimedAt, and returns the JobIDs. Several workers call it at once: two workers must never claim the same
    job, and a worker must not wait for another's open transaction. It may return fewer jobs instead.""",
     """CREATE TABLE dbo.Jobs (JobID INT NOT NULL PRIMARY KEY, CreatedAt DATETIME2 NOT NULL, ClaimedAt DATETIME2 NULL, FinishedAt DATETIME2 NULL, WorkerID INT NULL);
INSERT INTO dbo.Jobs VALUES (1, '2024-01-01', DATEADD(MINUTE, -10, SYSUTCDATETIME()), NULL, 9), (2, '2024-01-02', SYSUTCDATETIME(), NULL, 9),
    (3, '2024-01-03', NULL, NULL, NULL), (4, '2024-01-04', NULL, NULL, NULL), (5, '2024-01-05', NULL, NULL, NULL), (6, '2023-01-01', '2023-01-01', '2023-01-01', 9);""",
     check_lease, LEASE.format(expired=" OR ClaimedAt < DATEADD(MINUTE, -5, SYSUTCDATETIME())"), LEASE.format(expired=""))

task("orders_before", "sqlserver-ml-features/03-temporal-features", """
    dbo.Orders has OrderID, CustomerID and OrderedAt (DATETIME2). For a fraud model, return OrderID and
    PriorOrders30d for every order: how many orders the same customer placed in the 30 days before it. Count orders
    from exactly 30 days earlier up to, but not including, the moment of the order itself. Orders at the same moment
    do not count each other.""",
     """CREATE TABLE dbo.Orders (OrderID INT NOT NULL PRIMARY KEY, CustomerID INT NOT NULL, OrderedAt DATETIME2(0) NOT NULL);
INSERT INTO dbo.Orders VALUES (1, 1, '2024-01-01 12:00'), (2, 1, '2024-01-31 12:00'), (3, 1, '2024-01-31 12:00'), (4, 1, '2024-01-31 12:01'),
    (5, 1, '2024-06-01 00:00'), (6, 2, '2024-01-31 12:00');""",
     rows([(1, 0), (2, 1), (3, 1), (4, 2), (5, 0), (6, 0)]),
     """SELECT o.OrderID, (SELECT COUNT(*) FROM dbo.Orders p WHERE p.CustomerID = o.CustomerID AND p.OrderedAt < o.OrderedAt
    AND p.OrderedAt >= DATEADD(DAY, -30, o.OrderedAt)) AS PriorOrders30d FROM dbo.Orders o;""",
     """SELECT o.OrderID, (SELECT COUNT(*) FROM dbo.Orders p WHERE p.CustomerID = o.CustomerID AND p.OrderedAt < o.OrderedAt
    AND DATEDIFF(DAY, p.OrderedAt, o.OrderedAt) <= 30) AS PriorOrders30d FROM dbo.Orders o;""")


def check_compressed(ctx):
    states = dict(ctx.all("""SELECT state_desc, SUM(total_rows - ISNULL(deleted_rows, 0)) FROM sys.dm_db_column_store_row_group_physical_stats
        WHERE object_id = OBJECT_ID('dbo.FactSales') AND state_desc <> 'TOMBSTONE' GROUP BY state_desc"""))
    return None if states == {"COMPRESSED": 5000} else f"rowgroups by state: {states}"


task("compress_rowgroups", "sqlserver-reference/09-columnstore-indexes", """
    dbo.FactSales has a clustered columnstore index named CCI_FactSales. After a small nightly load its newest rows
    sit in an open delta rowgroup. Write the statement that moves them into compressed rowgroups now, without
    rebuilding the index.""",
     """CREATE TABLE dbo.FactSales (ID INT NOT NULL, Amount INT NOT NULL, INDEX CCI_FactSales CLUSTERED COLUMNSTORE);
INSERT INTO dbo.FactSales SELECT TOP (5000) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)), 1 FROM sys.all_objects a CROSS JOIN sys.all_objects b;""",
     check_compressed, "ALTER INDEX CCI_FactSales ON dbo.FactSales REORGANIZE WITH (COMPRESS_ALL_ROW_GROUPS = ON);",
     "ALTER INDEX CCI_FactSales ON dbo.FactSales REORGANIZE;")


def check_view(ctx):
    c = ctx.connect()
    for sql, allowed, why in (
            ("INSERT INTO dbo.NorthCustomers (CustomerID, CustomerName, Region) VALUES (10, N'Ann', 'North')", True, "a valid insert is rejected"),
            ("UPDATE dbo.NorthCustomers SET CustomerName = N'Bea' WHERE CustomerID = 10", True, "a valid update is rejected"),
            ("INSERT INTO dbo.NorthCustomers (CustomerID, CustomerName, Region) VALUES (11, N'Cy', 'South')", False, "a South customer can be inserted"),
            ("UPDATE dbo.NorthCustomers SET Region = 'South' WHERE CustomerID = 10", False, "a customer can be moved out of the view"),
            ("DROP TABLE dbo.Customers", False, "the table can be dropped although the view depends on it")):
        if ctx.fails(c, sql) == allowed:
            return why
    return None if ctx.value("SELECT COUNT(*) FROM dbo.NorthCustomers") == 2 else "the view returns the wrong rows"


VIEW = """CREATE VIEW dbo.NorthCustomers{binding} AS
SELECT CustomerID, CustomerName, Region FROM dbo.Customers WHERE Region = 'North'{option};"""
task("guarded_view", "sqlserver-reference/05-views", """
    dbo.Customers has CustomerID, CustomerName and Region. Create the view dbo.NorthCustomers with those three columns
    for customers in the region 'North'. Users insert and update through the view. It must reject any insert or
    update that would leave a customer outside the North region, and the table must not be droppable while the view
    exists.""",
     """CREATE TABLE dbo.Customers (CustomerID INT NOT NULL PRIMARY KEY, CustomerName NVARCHAR(50) NOT NULL, Region VARCHAR(20) NOT NULL);
INSERT INTO dbo.Customers VALUES (1, N'Old', 'North'), (2, N'Far', 'South');""", check_view,
     VIEW.format(binding=" WITH SCHEMABINDING", option="\nWITH CHECK OPTION"), VIEW.format(binding="", option=""))


def check_iso(ctx):
    bad = ctx.one("""SELECT SUM(CASE WHEN ISOWeek = DATEPART(ISO_WEEK, [Date]) THEN 0 ELSE 1 END),
        SUM(CASE WHEN ISOYear = YEAR(DATEADD(DAY, 3 - DATEDIFF(DAY, '19000101', [Date]) % 7, [Date])) THEN 0 ELSE 1 END),
        SUM(CASE WHEN WeekStart = DATEADD(DAY, -(DATEDIFF(DAY, '19000101', [Date]) % 7), [Date]) THEN 0 ELSE 1 END), COUNT(*) FROM dbo.DimDate""")
    return None if tuple(bad) == (0, 0, 0, 2192) else f"wrong weeks, years, week starts and total rows: {tuple(bad)}"


ISO = """ALTER TABLE dbo.DimDate ADD ISOYear INT NULL, ISOWeek INT NULL, WeekStart DATE NULL;
GO
UPDATE dbo.DimDate SET ISOWeek = DATEPART(ISO_WEEK, [Date]), ISOYear = {year},
    WeekStart = DATEADD(DAY, -(DATEDIFF(DAY, '19000101', [Date]) % 7), [Date]);"""
task("iso_weeks", "sqlserver-power-bi/01-date-dimension", """
    dbo.DimDate has a [Date] (DATE) column with one row per day from 2020 to 2025. Add and fill three columns for a
    Power BI report by ISO week: ISOYear (INT), ISOWeek (INT) and WeekStart (DATE, the Monday of the week). ISOYear
    is the year the ISO week belongs to. The script runs on servers with different language settings.""",
     """CREATE TABLE dbo.DimDate ([Date] DATE NOT NULL PRIMARY KEY);
INSERT INTO dbo.DimDate SELECT TOP (2192) DATEADD(DAY, ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) - 1, '20200101') FROM sys.all_objects a CROSS JOIN sys.all_objects b;""",
     check_iso, ISO.format(year="YEAR(DATEADD(DAY, 3 - DATEDIFF(DAY, '19000101', [Date]) % 7, [Date]))"), ISO.format(year="YEAR([Date])"))
