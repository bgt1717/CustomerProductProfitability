
USE CustomerProductProfitability;
GO

CREATE OR ALTER VIEW dbo.vw_Profitability
AS

SELECT
    -- Order information
    o.OrderID,
    od.OrderDetailID,
    o.OrderDate,

    -- Customer information
    c.CustomerID,
    c.CustomerName,
    c.Segment,
    c.Region AS CustomerRegion,

    -- Product information
    p.ProductID,
    p.ProductName,
    p.Category,

    -- Sales information
    od.Quantity,
    od.UnitPrice,
    od.UnitCost,
    od.DiscountRate,

    -- Gross revenue before discounts
    CAST(
        od.Quantity * od.UnitPrice
        AS DECIMAL(18,2)
    ) AS Revenue,

    -- Discount amount
    CAST(
        od.Quantity * od.UnitPrice * od.DiscountRate
        AS DECIMAL(18,2)
    ) AS DiscountAmount,

    -- Revenue after discounts
    CAST(
        od.Quantity * od.UnitPrice
        * (1 - od.DiscountRate)
        AS DECIMAL(18,2)
    ) AS NetSales,

    -- Total product cost
    CAST(
        od.Quantity * od.UnitCost
        AS DECIMAL(18,2)
    ) AS TotalCost,

    -- Gross profit after discounts and product costs
    CAST(
        (od.Quantity * od.UnitPrice * (1 - od.DiscountRate))
        - (od.Quantity * od.UnitCost)
        AS DECIMAL(18,2)
    ) AS GrossProfit,

    -- Gross profit margin
    CAST(
        (
            (od.Quantity * od.UnitPrice * (1 - od.DiscountRate))
            - (od.Quantity * od.UnitCost)
        )
        / NULLIF(
            od.Quantity * od.UnitPrice * (1 - od.DiscountRate),
            0
        )
        AS DECIMAL(10,4)
    ) AS GrossProfitMargin

FROM dbo.OrderDetails od

INNER JOIN dbo.Orders o
    ON od.OrderID = o.OrderID

INNER JOIN dbo.Customers c
    ON o.CustomerID = c.CustomerID

INNER JOIN dbo.Products p
    ON od.ProductID = p.ProductID;
GO
