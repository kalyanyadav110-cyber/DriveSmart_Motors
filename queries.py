"""
queries.py
Single Responsibility: hold the 15 read-only queries from Task 5 as data
(not scattered inline SQL strings across the UI). Each entry is a small
QueryDef describing how to run it and how to explain it in the UI.
"""
from dataclasses import dataclass, field
from typing import Callable, Optional

from database import run_query


@dataclass
class QueryDef:
    key: str
    title: str
    category: str
    sql: str
    explanation: str
    needs_param: Optional[str] = None  # e.g. "car_id" if the query needs a widget input


QUERIES: list[QueryDef] = [
    QueryDef(
        key="q1",
        title="Q1: Cars Available for Sale",
        category="Required",
        sql="""
            SELECT CarID, Make, Model, Year, Colour, Mileage, FuelType, Transmission, Price
            FROM Cars
            WHERE Status = 'Available'
            ORDER BY Price ASC;
        """,
        explanation="Vehicles currently in stock and ready to sell, cheapest first.",
    ),
    QueryDef(
        key="q2",
        title="Q2: Sales by Staff Member",
        category="Required",
        sql="""
            SELECT s.StaffID, st.FirstName || ' ' || st.LastName AS StaffName,
                   COUNT(*) AS TotalSales, SUM(s.SalePrice) AS TotalRevenue
            FROM Sales s
            JOIN Staff st ON s.StaffID = st.StaffID
            GROUP BY s.StaffID, st.FirstName, st.LastName
            ORDER BY TotalRevenue DESC;
        """,
        explanation="Number of cars sold and revenue generated per staff member.",
    ),
    QueryDef(
        key="q3",
        title="Q3: Sales by Date",
        category="Required",
        sql="""
            SELECT s.SaleID, s.SaleDate, c.Make, c.Model,
                   cu.FirstName || ' ' || cu.LastName AS CustomerName, s.SalePrice
            FROM Sales s
            JOIN Cars c ON s.CarID = c.CarID
            JOIN Customers cu ON s.CustomerID = cu.CustomerID
            ORDER BY s.SaleDate ASC;
        """,
        explanation="Every completed sale in chronological order.",
    ),
    QueryDef(
        key="q4",
        title="Q4: Total Sales Revenue",
        category="Required",
        sql="""
            SELECT COUNT(*) AS TotalTransactions,
                   SUM(SalePrice) AS TotalRevenue,
                   ROUND(AVG(SalePrice), 2) AS AverageSalePrice
            FROM Sales;
        """,
        explanation="Top-level summary: total transactions, revenue and average sale price.",
    ),
    QueryDef(
        key="q5",
        title="Q5: Cars with Upcoming or Past Services",
        category="Required",
        sql="""
            SELECT c.CarID, c.Make, c.Model, sv.ServiceDate, sv.ServiceType,
                   CASE WHEN sv.ServiceDate >= CURRENT_DATE THEN 'Upcoming' ELSE 'Past' END AS ServiceStatus
            FROM Services sv
            JOIN Cars c ON sv.CarID = c.CarID
            ORDER BY sv.ServiceDate DESC;
        """,
        explanation="Every service record, classified as Upcoming or Past relative to today.",
    ),
    QueryDef(
        key="q6",
        title="Q6: Customer Purchase Histories",
        category="Required",
        sql="""
            SELECT cu.CustomerID, cu.FirstName || ' ' || cu.LastName AS CustomerName,
                   c.Make, c.Model, s.SaleDate, s.SalePrice
            FROM Sales s
            JOIN Customers cu ON s.CustomerID = cu.CustomerID
            JOIN Cars c ON s.CarID = c.CarID
            ORDER BY cu.CustomerID, s.SaleDate;
        """,
        explanation="Full purchase history for every customer who has bought a car.",
    ),
    QueryDef(
        key="q7",
        title="Q7: Top-Selling Car Makes",
        category="Additional",
        sql="""
            SELECT c.Make, COUNT(*) AS UnitsSold, SUM(s.SalePrice) AS Revenue
            FROM Sales s
            JOIN Cars c ON s.CarID = c.CarID
            GROUP BY c.Make
            ORDER BY Revenue DESC;
        """,
        explanation="Units sold and revenue generated per manufacturer.",
    ),
    QueryDef(
        key="q8",
        title="Q8: Average Sale Price by Fuel Type",
        category="Additional",
        sql="""
            SELECT c.FuelType, COUNT(*) AS UnitsSold, ROUND(AVG(s.SalePrice), 2) AS AvgSalePrice
            FROM Sales s
            JOIN Cars c ON s.CarID = c.CarID
            GROUP BY c.FuelType
            ORDER BY AvgSalePrice DESC;
        """,
        explanation="Compares average sale price across Petrol, Diesel, Hybrid and Electric.",
    ),
    QueryDef(
        key="q9",
        title="Q9: Staff Service Performance",
        category="Additional",
        sql="""
            SELECT st.StaffID, st.FirstName || ' ' || st.LastName AS StaffName, st.JobTitle,
                   COUNT(*) AS ServicesPerformed, SUM(sv.ServiceCost) AS TotalServiceRevenue
            FROM Services sv
            JOIN Staff st ON sv.StaffID = st.StaffID
            GROUP BY st.StaffID, st.FirstName, st.LastName, st.JobTitle
            ORDER BY ServicesPerformed DESC;
        """,
        explanation="Number of services performed and revenue generated per workshop staff member.",
    ),
    QueryDef(
        key="q10",
        title="Q10: Revenue by Payment Method",
        category="Additional",
        sql="""
            SELECT PaymentMethod, COUNT(*) AS NumberOfSales, SUM(SalePrice) AS TotalRevenue
            FROM Sales
            GROUP BY PaymentMethod
            ORDER BY TotalRevenue DESC;
        """,
        explanation="Popularity and revenue contribution of each payment method.",
    ),
    QueryDef(
        key="q11",
        title="Q11: Customers Who Have Not Yet Purchased",
        category="Additional",
        sql="""
            SELECT cu.CustomerID, cu.FirstName || ' ' || cu.LastName AS CustomerName, cu.Email
            FROM Customers cu
            LEFT JOIN Sales s ON cu.CustomerID = s.CustomerID
            WHERE s.SaleID IS NULL;
        """,
        explanation="Registered leads who have not yet completed a purchase.",
    ),
    QueryDef(
        key="q12",
        title="Q12: Cars Never Serviced",
        category="Additional",
        sql="""
            SELECT c.CarID, c.Make, c.Model
            FROM Cars c
            LEFT JOIN Services sv ON c.CarID = sv.CarID
            WHERE sv.ServiceID IS NULL;
        """,
        explanation="Vehicles that have never been through the workshop.",
    ),
    QueryDef(
        key="q13",
        title="Q13: Monthly Sales Revenue Trend",
        category="Additional",
        sql="""
            SELECT TO_CHAR(SaleDate, 'YYYY-MM') AS SaleMonth,
                   COUNT(*) AS SalesCount, SUM(SalePrice) AS MonthlyRevenue
            FROM Sales
            GROUP BY TO_CHAR(SaleDate, 'YYYY-MM')
            ORDER BY SaleMonth;
        """,
        explanation="Month-by-month sales count and revenue trend.",
    ),
    QueryDef(
        key="q14",
        title="Q14: Top 5 Most Expensive Available Cars",
        category="Additional",
        sql="""
            SELECT CarID, Make, Model, Year, Price
            FROM Cars
            WHERE Status = 'Available'
            ORDER BY Price DESC
            LIMIT 5;
        """,
        explanation="The five highest-value vehicles currently in stock.",
    ),
    QueryDef(
        key="q15",
        title="Q15: Full Service History for a Specific Car",
        category="Additional",
        sql="""
            SELECT c.Make, c.Model, sv.ServiceDate, sv.ServiceType, sv.ServiceCost, sv.Notes
            FROM Services sv
            JOIN Cars c ON sv.CarID = c.CarID
            WHERE c.CarID = %s
            ORDER BY sv.ServiceDate;
        """,
        explanation="Complete maintenance history for a single vehicle, chosen from a dropdown.",
        needs_param="car_id",
    ),
]


def run_query_def(qdef: QueryDef, param_value=None):
    if qdef.needs_param:
        return run_query(qdef.sql, (param_value,))
    return run_query(qdef.sql)
