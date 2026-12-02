USE CustomerProductProfitability;
GO

-- 1. Customers
CREATE TABLE dbo.Customers (
    CustomerID INT PRIMARY KEY,
    CustomerName VARCHAR(100) NOT NULL,
    Segment VARCHAR(50) NOT NULL,
    Region VARCHAR(50) NOT NULL,
    JoinDate DATE NOT NULL
);

-- 2. Products
CREATE TABLE dbo.Products (
    ProductID INT PRIMARY KEY,
    ProductName VARCHAR(100) NOT NULL,
    Category VARCHAR(50) NOT NULL,
    UnitPrice DECIMAL(12,2) NOT NULL,
    UnitCost DECIMAL(12,2) NOT NULL,

    CONSTRAINT CK_Products_Price CHECK (UnitPrice >= 0),
    CONSTRAINT CK_Products_Cost CHECK (UnitCost >= 0)
);

-- 3. Orders
CREATE TABLE dbo.Orders (
    OrderID INT PRIMARY KEY,
    CustomerID INT NOT NULL,
    OrderDate DATE NOT NULL,
    OrderRegion VARCHAR(50) NOT NULL,

    CONSTRAINT FK_Orders_Customers
        FOREIGN KEY (CustomerID)
        REFERENCES dbo.Customers(CustomerID)
);

-- 4. Order Details
CREATE TABLE dbo.OrderDetails (
    OrderDetailID INT PRIMARY KEY,
    OrderID INT NOT NULL,
    ProductID INT NOT NULL,
    Quantity INT NOT NULL,
    UnitPrice DECIMAL(12,2) NOT NULL,
    UnitCost DECIMAL(12,2) NOT NULL,
    DiscountRate DECIMAL(5,4) NOT NULL,

    CONSTRAINT FK_OrderDetails_Orders
        FOREIGN KEY (OrderID)
        REFERENCES dbo.Orders(OrderID),

    CONSTRAINT FK_OrderDetails_Products
        FOREIGN KEY (ProductID)
        REFERENCES dbo.Products(ProductID),

    CONSTRAINT CK_OrderDetails_Quantity
        CHECK (Quantity > 0),

    CONSTRAINT CK_OrderDetails_Discount
        CHECK (DiscountRate >= 0 AND DiscountRate <= 1),

    CONSTRAINT CK_OrderDetails_Price
        CHECK (UnitPrice >= 0 AND UnitCost >= 0)
);
GO

-- Create indexes to improve query performance
CREATE INDEX IX_Orders_CustomerID
ON dbo.Orders(CustomerID);

CREATE INDEX IX_Orders_OrderDate
ON dbo.Orders(OrderDate);

CREATE INDEX IX_OrderDetails_OrderID
ON dbo.OrderDetails(OrderID);

CREATE INDEX IX_OrderDetails_ProductID
ON dbo.OrderDetails(ProductID);
GO