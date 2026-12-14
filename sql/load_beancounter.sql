/* =====================================================================
   Bean Counter Coffee Co. - load the CLEAN course files into SQL Server
   Used by Lab 1.4 (Folding detective) and Lab 5.3 (incremental refresh).

   Works with SQL Server 2017+ (Express, Developer or a classroom VM).
   1. Unzip BeanCounter.zip to C:\BeanCounter\  (the service account must be able to read it)
   2. Open this file in SSMS or VS Code (mssql extension) and run it all.
   ===================================================================== */
IF DB_ID('BeanCounter') IS NULL
    CREATE DATABASE BeanCounter;
GO
USE BeanCounter;
GO

DROP VIEW IF EXISTS dbo.vw_DailyStoreSales;
DROP VIEW IF EXISTS dbo.vw_SalesLine;
DROP TABLE IF EXISTS dbo.Sales;
DROP TABLE IF EXISTS dbo.Products;
DROP TABLE IF EXISTS dbo.Stores;
DROP TABLE IF EXISTS dbo.Members;
DROP TABLE IF EXISTS dbo.Budget;
DROP TABLE IF EXISTS dbo.Weather;
DROP TABLE IF EXISTS dbo.RegionManagers;
GO

CREATE TABLE dbo.Sales (
    OrderID        VARCHAR(12)   NOT NULL,
    OrderLine      TINYINT       NOT NULL,
    OrderDate      DATE          NOT NULL,
    OrderTime      TIME(0)       NOT NULL,
    StoreID        CHAR(3)       NOT NULL,
    Channel        VARCHAR(20)   NOT NULL,
    MemberID       VARCHAR(10)   NOT NULL,
    ProductID      CHAR(4)       NOT NULL,
    Quantity       SMALLINT      NOT NULL,
    UnitPrice      DECIMAL(9,2)  NOT NULL,
    DiscountAmount DECIMAL(9,2)  NOT NULL,
    ShipDate       DATE          NULL,
    CONSTRAINT PK_Sales PRIMARY KEY (OrderID, OrderLine)
);

CREATE TABLE dbo.Products (
    ProductID    CHAR(4)      NOT NULL PRIMARY KEY,
    ProductName  VARCHAR(60)  NOT NULL,
    Category     VARCHAR(30)  NOT NULL,
    Subcategory  VARCHAR(30)  NOT NULL,
    Temperature  VARCHAR(10)  NOT NULL,
    IsSeasonal   VARCHAR(3)   NOT NULL,
    SeasonMonths VARCHAR(20)  NULL,
    LaunchDate   DATE         NULL,
    UnitCost     DECIMAL(9,2) NOT NULL,
    ListPrice    DECIMAL(9,2) NOT NULL
);

CREATE TABLE dbo.Stores (
    StoreID    CHAR(3)      NOT NULL PRIMARY KEY,
    StoreName  VARCHAR(40)  NOT NULL,
    City       VARCHAR(40)  NOT NULL,
    State      CHAR(2)      NOT NULL,
    Region     VARCHAR(20)  NOT NULL,
    StoreType  VARCHAR(20)  NOT NULL,
    OpenDate   DATE         NOT NULL,
    CloseDate  DATE         NULL,
    SquareFeet INT          NULL,
    Latitude   DECIMAL(9,4) NULL,
    Longitude  DECIMAL(9,4) NULL
);

CREATE TABLE dbo.Members (
    MemberID    VARCHAR(10)  NOT NULL PRIMARY KEY,
    FirstName   VARCHAR(40)  NOT NULL,
    LastName    VARCHAR(40)  NOT NULL,
    Email       VARCHAR(80)  NULL,
    JoinDate    DATE         NULL,
    BirthYear   SMALLINT     NULL,
    Tier        VARCHAR(10)  NOT NULL,
    HomeStoreID CHAR(3)      NULL,
    City        VARCHAR(40)  NULL,
    State       CHAR(2)      NULL,
    EmailOptIn  VARCHAR(5)   NOT NULL
);

CREATE TABLE dbo.Budget (
    StoreID      CHAR(3)       NOT NULL,
    Category     VARCHAR(30)   NOT NULL,
    MonthStart   DATE          NOT NULL,
    BudgetAmount DECIMAL(12,2) NOT NULL
);

CREATE TABLE dbo.Weather (
    [Date]    DATE         NOT NULL,
    City      VARCHAR(40)  NOT NULL,
    State     CHAR(2)      NOT NULL,
    HighTempF SMALLINT     NOT NULL,
    LowTempF  SMALLINT     NOT NULL,
    PrecipIn  DECIMAL(6,2) NOT NULL
);

CREATE TABLE dbo.RegionManagers (
    Region       VARCHAR(20) NOT NULL PRIMARY KEY,
    ManagerName  VARCHAR(60) NOT NULL,
    ManagerEmail VARCHAR(80) NOT NULL
);
GO

BULK INSERT dbo.Sales          FROM 'C:\BeanCounter\clean\sales.csv'           WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', CODEPAGE = '65001', KEEPNULLS, TABLOCK);
BULK INSERT dbo.Products       FROM 'C:\BeanCounter\clean\products.csv'        WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', CODEPAGE = '65001', KEEPNULLS);
BULK INSERT dbo.Stores         FROM 'C:\BeanCounter\clean\stores.csv'          WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', CODEPAGE = '65001', KEEPNULLS);
BULK INSERT dbo.Members        FROM 'C:\BeanCounter\clean\members.csv'         WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', CODEPAGE = '65001', KEEPNULLS);
BULK INSERT dbo.Budget         FROM 'C:\BeanCounter\clean\budget.csv'          WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', CODEPAGE = '65001', KEEPNULLS);
BULK INSERT dbo.Weather        FROM 'C:\BeanCounter\clean\weather.csv'         WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', CODEPAGE = '65001', KEEPNULLS);
BULK INSERT dbo.RegionManagers FROM 'C:\BeanCounter\clean\region_managers.csv' WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDQUOTE = '"', CODEPAGE = '65001', KEEPNULLS);
GO

/* Upstream logic lives in views: Power BI connects to these instead of re-deriving them. */
CREATE VIEW dbo.vw_SalesLine AS
SELECT s.OrderID, s.OrderLine, s.OrderDate, s.OrderTime, s.StoreID, s.Channel, s.MemberID, s.ProductID,
       s.Quantity, s.UnitPrice, s.DiscountAmount, s.ShipDate,
       CAST(s.Quantity * s.UnitPrice - s.DiscountAmount AS DECIMAL(11,2)) AS NetAmount
FROM dbo.Sales AS s;
GO

CREATE VIEW dbo.vw_DailyStoreSales AS
SELECT s.OrderDate, s.StoreID,
       SUM(s.Quantity * s.UnitPrice - s.DiscountAmount) AS NetSales,
       COUNT(DISTINCT s.OrderID) AS Orders
FROM dbo.Sales AS s
GROUP BY s.OrderDate, s.StoreID;
GO

CREATE INDEX IX_Sales_OrderDate ON dbo.Sales (OrderDate) INCLUDE (StoreID, ProductID, Quantity, UnitPrice, DiscountAmount);
GO

/* Smoke test - compare with the checkpoints in Lab 1.4 */
SELECT 'Sales rows' AS [check], COUNT(*) AS [value] FROM dbo.Sales
UNION ALL SELECT 'Members (incl. GUEST)', COUNT(*) FROM dbo.Members
UNION ALL SELECT 'Budget rows', COUNT(*) FROM dbo.Budget
UNION ALL SELECT 'Weather rows', COUNT(*) FROM dbo.Weather;
GO
