
USE CustomerProductProfitability;
GO

-- =============================================
-- 1. PRODUCT PROFITABILITY
-- =============================================

CREATE OR ALTER VIEW dbo.vw_ProductProfitability
AS
SELECT
    ProductID,
    ProductName,
    Category,

    SUM(Quantity) AS UnitsSold,
    COUNT(DISTINCT OrderID) AS TotalOrders,

    CAST(SUM(Revenue) AS DECIMAL(18,2)) AS TotalRevenue,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS TotalDiscounts,
    CAST(SUM(NetSales) AS DECIMAL(18,2)) AS TotalNetSales,
    CAST(SUM(TotalCost) AS DECIMAL(18,2)) AS TotalCost,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS TotalGrossProfit,

    CAST(
        SUM(GrossProfit) / NULLIF(SUM(NetSales), 0)
        AS DECIMAL(10,4)
    ) AS ProfitMargin

FROM dbo.vw_Profitability

GROUP BY
    ProductID,
    ProductName,
    Category;
GO


-- =============================================
-- 2. CUSTOMER PROFITABILITY
-- =============================================

CREATE OR ALTER VIEW dbo.vw_CustomerProfitability
AS
SELECT
    CustomerID,
    CustomerName,
    Segment,
    CustomerRegion,

    COUNT(DISTINCT OrderID) AS TotalOrders,
    SUM(Quantity) AS UnitsPurchased,

    CAST(SUM(Revenue) AS DECIMAL(18,2)) AS TotalRevenue,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS TotalDiscounts,
    CAST(SUM(NetSales) AS DECIMAL(18,2)) AS TotalNetSales,
    CAST(SUM(TotalCost) AS DECIMAL(18,2)) AS TotalCost,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS TotalGrossProfit,

    CAST(
        SUM(GrossProfit) / NULLIF(SUM(NetSales), 0)
        AS DECIMAL(10,4)
    ) AS ProfitMargin

FROM dbo.vw_Profitability

GROUP BY
    CustomerID,
    CustomerName,
    Segment,
    CustomerRegion;
GO


-- =============================================
-- 3. REGIONAL PROFITABILITY
-- =============================================

CREATE OR ALTER VIEW dbo.vw_RegionalProfitability
AS
SELECT
    CustomerRegion AS Region,

    COUNT(DISTINCT OrderID) AS TotalOrders,
    COUNT(DISTINCT CustomerID) AS TotalCustomers,
    SUM(Quantity) AS UnitsSold,

    CAST(SUM(Revenue) AS DECIMAL(18,2)) AS TotalRevenue,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS TotalDiscounts,
    CAST(SUM(NetSales) AS DECIMAL(18,2)) AS TotalNetSales,
    CAST(SUM(TotalCost) AS DECIMAL(18,2)) AS TotalCost,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS TotalGrossProfit,

    CAST(
        SUM(GrossProfit) / NULLIF(SUM(NetSales), 0)
        AS DECIMAL(10,4)
    ) AS ProfitMargin

FROM dbo.vw_Profitability

GROUP BY CustomerRegion;
GO


-- =============================================
-- 4. DISCOUNT ANALYSIS
-- =============================================

CREATE OR ALTER VIEW dbo.vw_DiscountAnalysis
AS
SELECT
    CASE
        WHEN DiscountRate = 0 THEN '0%'
        WHEN DiscountRate <= 0.05 THEN '1-5%'
        WHEN DiscountRate <= 0.10 THEN '6-10%'
        WHEN DiscountRate <= 0.15 THEN '11-15%'
        WHEN DiscountRate <= 0.20 THEN '16-20%'
        ELSE '21-25%'
    END AS DiscountBand,

    COUNT(*) AS TotalOrderLines,
    SUM(Quantity) AS UnitsSold,

    CAST(SUM(Revenue) AS DECIMAL(18,2)) AS TotalRevenue,
    CAST(SUM(DiscountAmount) AS DECIMAL(18,2)) AS TotalDiscounts,
    CAST(SUM(NetSales) AS DECIMAL(18,2)) AS TotalNetSales,
    CAST(SUM(GrossProfit) AS DECIMAL(18,2)) AS TotalGrossProfit,

    CAST(
        SUM(GrossProfit) / NULLIF(SUM(NetSales), 0)
        AS DECIMAL(10,4)
    ) AS ProfitMargin

FROM dbo.vw_Profitability

GROUP BY
    CASE
        WHEN DiscountRate = 0 THEN '0%'
        WHEN DiscountRate <= 0.05 THEN '1-5%'
        WHEN DiscountRate <= 0.10 THEN '6-10%'
        WHEN DiscountRate <= 0.15 THEN '11-15%'
        WHEN DiscountRate <= 0.20 THEN '16-20%'
        ELSE '21-25%'
    END;
GO
