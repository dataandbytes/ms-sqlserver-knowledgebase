---
topic: Star schema in SQL Server for Power BI, with surrogate keys, an unknown member and reporting views
keywords: [star schema, fact table, dimension, surrogate key, unknown member, grain, reporting view, foreign key, Power BI model]
use_when: Designing the SQL Server tables and views that feed a Power BI model, or fixing a model built on one wide table or on source system tables.
---

# Star Schema for Power BI

Dimensions filter, facts are summed, and relationships run one-to-many from dimension to fact. This example uses `dw.DimDate` from the date dimension topic.

```sql
CREATE TABLE dw.DimCustomer (
    CustomerKey  INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_DimCustomer PRIMARY KEY,
    CustomerCode VARCHAR(20)       NOT NULL CONSTRAINT UQ_DimCustomer_Code UNIQUE,  -- source key
    CustomerName NVARCHAR(100)     NOT NULL,
    Region       NVARCHAR(50)      NOT NULL
);
CREATE TABLE dw.DimProduct (
    ProductKey  INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_DimProduct PRIMARY KEY,
    ProductCode VARCHAR(20)       NOT NULL CONSTRAINT UQ_DimProduct_Code UNIQUE,
    ProductName NVARCHAR(100)     NOT NULL,
    Category    NVARCHAR(50)      NOT NULL
);

-- Grain: one row per order line
CREATE TABLE dw.FactSales (
    SalesKey      BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_FactSales PRIMARY KEY,
    OrderDateKey  INT           NOT NULL CONSTRAINT FK_FactSales_Date     REFERENCES dw.DimDate (DateKey),
    CustomerKey   INT           NOT NULL CONSTRAINT FK_FactSales_Customer REFERENCES dw.DimCustomer (CustomerKey),
    ProductKey    INT           NOT NULL CONSTRAINT FK_FactSales_Product  REFERENCES dw.DimProduct (ProductKey),
    OrderDateTime DATETIME2(0)  NOT NULL,   -- incremental refresh filters on this
    Quantity      INT           NOT NULL,
    NetAmount     DECIMAL(19,4) NOT NULL,
    CostAmount    DECIMAL(19,4) NOT NULL,
    ModifiedAt    DATETIME2(0)  NOT NULL CONSTRAINT DF_FactSales_Modified DEFAULT SYSUTCDATETIME()
);
GO

-- Unknown members, so a fact row with a missing or late dimension row still loads and still counts
SET IDENTITY_INSERT dw.DimCustomer ON;
INSERT INTO dw.DimCustomer (CustomerKey, CustomerCode, CustomerName, Region)
VALUES (0, '?', N'Unknown', N'Unknown');
SET IDENTITY_INSERT dw.DimCustomer OFF;
SET IDENTITY_INSERT dw.DimProduct ON;
INSERT INTO dw.DimProduct (ProductKey, ProductCode, ProductName, Category)
VALUES (0, '?', N'Unknown', N'Unknown');
SET IDENTITY_INSERT dw.DimProduct OFF;
GO
```

Load the fact by looking up surrogate keys, falling back to the unknown member:

```sql
CREATE TABLE dw.StageSales (
    OrderDateTime DATETIME2(0) NOT NULL, CustomerCode VARCHAR(20) NULL, ProductCode VARCHAR(20) NULL,
    Quantity INT NOT NULL, NetAmount DECIMAL(19,4) NOT NULL, CostAmount DECIMAL(19,4) NOT NULL
);
GO
CREATE PROCEDURE dw.LoadFactSales AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO dw.FactSales (OrderDateKey, CustomerKey, ProductKey, OrderDateTime, Quantity, NetAmount, CostAmount)
    SELECT CONVERT(INT, CONVERT(CHAR(8), s.OrderDateTime, 112)),
           ISNULL(c.CustomerKey, 0), ISNULL(p.ProductKey, 0),
           s.OrderDateTime, s.Quantity, s.NetAmount, s.CostAmount
    FROM dw.StageSales s
    LEFT JOIN dw.DimCustomer c ON c.CustomerCode = s.CustomerCode
    LEFT JOIN dw.DimProduct  p ON p.ProductCode  = s.ProductCode;
END;
GO
```

Give Power BI views, not tables. A view keeps the model stable when a table changes, and names columns for report authors:

```sql
CREATE VIEW pbi.Customer AS
SELECT CustomerKey, CustomerName AS [Customer], Region FROM dw.DimCustomer;
GO
CREATE VIEW pbi.Product AS
SELECT ProductKey, ProductName AS [Product], Category FROM dw.DimProduct;
GO
CREATE VIEW pbi.Sales AS
SELECT OrderDateKey, CustomerKey, ProductKey, OrderDateTime, Quantity,
       NetAmount AS [Net Amount], CostAmount AS [Cost Amount], ModifiedAt
FROM dw.FactSales;
GO
```

**Key rules:**
- State the grain of each fact in one sentence before adding columns. Two grains need two fact tables.
- List columns in views. With `SELECT *`, the view's metadata goes stale when the table changes.
- Keep each view to one table with renames and simple joins. Logic stacked in nested views is hard to tune and repeats in every query.
- Join facts through shared dimensions, never fact to fact.
- Hide key columns in the model so authors use the dimension attributes.
