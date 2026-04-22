-- =============================================================================
-- Northwind Database Production-Quality SQL Queries
-- Compatible with SQL Server
-- =============================================================================

USE Northwind;
GO

-- =============================================================================
-- Query 1: Total Revenue by Product Category
-- Revenue = UnitPrice * Quantity * (1 - Discount)
-- Sorted descending by revenue
-- =============================================================================

SELECT
    c.CategoryName,
    SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)) AS TotalRevenue
FROM [Order Details] od
    INNER JOIN Products p ON od.ProductID = p.ProductID
    INNER JOIN Categories c ON p.CategoryID = c.CategoryID
GROUP BY c.CategoryName
ORDER BY TotalRevenue DESC;
GO

-- =============================================================================
-- Query 2: Top 10 Customers by Total Order Value
-- Includes CustomerID, CompanyName, most recent order date
-- =============================================================================

SELECT TOP 10
    c.CustomerID,
    c.CompanyName,
    SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)) AS TotalOrderValue,
    MAX(o.OrderDate) AS MostRecentOrderDate
FROM Customers c
    INNER JOIN Orders o ON c.CustomerID = o.CustomerID
    INNER JOIN [Order Details] od ON o.OrderID = od.OrderID
GROUP BY c.CustomerID, c.CompanyName
ORDER BY TotalOrderValue DESC;
GO

-- =============================================================================
-- Query 3: Find All Delayed Orders
-- Where shipped date is more than 7 days after order date
-- Adds delay_flag = 'Delayed'
-- =============================================================================

SELECT
    o.OrderID,
    o.CustomerID,
    o.OrderDate,
    o.ShippedDate,
    DATEDIFF(DAY, o.OrderDate, o.ShippedDate) AS DaysElapsed,
    'Delayed' AS delay_flag
FROM Orders o
WHERE o.ShippedDate IS NOT NULL
    AND DATEDIFF(DAY, o.OrderDate, o.ShippedDate) > 7;
GO

-- =============================================================================
-- Stored Procedure: Get Revenue by Category
-- Returns revenue totals grouped by category
-- =============================================================================

IF OBJECT_ID('dbo.usp_RevenueByCategory', 'P') IS NOT NULL
    DROP PROCEDURE dbo.usp_RevenueByCategory;
GO

CREATE PROCEDURE dbo.usp_RevenueByCategory
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        c.CategoryName,
        SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)) AS TotalRevenue
    FROM [Order Details] od
        INNER JOIN Products p ON od.ProductID = p.ProductID
        INNER JOIN Categories c ON p.CategoryID = c.CategoryID
    GROUP BY c.CategoryName
    ORDER BY TotalRevenue DESC;
END;
GO

-- Execute the stored procedure
EXEC dbo.usp_RevenueByCategory;
GO