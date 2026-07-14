"""
use_cases.py
Single Responsibility: implement the dealership's real business operations
(the "Use Cases for the System" required by Task 6a) as plain functions
that the UI layer calls. No Streamlit widgets live in this file — only
business logic and parameterized SQL, kept separate so the same use cases
could be reused by a CLI, a test suite, or a different UI later.
"""
from database import run_action, run_query, run_transaction
import streamlit as st


# ---------- Lookups used to populate dropdowns in the UI ----------

@st.cache_data(ttl=300, show_spinner=False)
def list_available_cars():
    return run_query(
        "SELECT CarID, Make, Model, Year, Price FROM Cars "
        "WHERE Status = 'Available' ORDER BY Make, Model;"
    )


@st.cache_data(ttl=300, show_spinner=False)
def list_all_cars():
    return run_query("SELECT CarID, Make, Model, Status FROM Cars ORDER BY CarID;")


@st.cache_data(ttl=300, show_spinner=False)
def list_customers():
    return run_query(
        "SELECT CustomerID, FirstName || ' ' || LastName AS Name FROM Customers ORDER BY Name;"
    )


@st.cache_data(ttl=300, show_spinner=False)
def list_staff():
    return run_query(
        "SELECT StaffID, FirstName || ' ' || LastName AS Name, JobTitle FROM Staff ORDER BY Name;"
    )


# ---------- Use Case 1: Add a new customer ----------

def add_customer(first_name, last_name, address, city, postcode, phone, email) -> int:
    return run_action(
        """
        INSERT INTO Customers (FirstName, LastName, Address, City, Postcode, Phone, Email)
        VALUES (%s, %s, %s, %s, %s, %s, %s);
        """,
        (first_name, last_name, address, city, postcode, phone, email),
    )


# ---------- Use Case 2: Add a new car to stock ----------

def add_car(make, model, year, colour, mileage, fuel_type, transmission, price, purchase_date) -> int:
    return run_action(
        """
        INSERT INTO Cars (Make, Model, Year, Colour, Mileage, FuelType, Transmission, Price, Status, PurchaseDate)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Available', %s);
        """,
        (make, model, year, colour, mileage, fuel_type, transmission, price, purchase_date),
    )


# ---------- Use Case 3: Register a sale (car + customer + staff, atomically) ----------

def register_sale(car_id, customer_id, staff_id, sale_date, sale_price, payment_method) -> None:
    """Inserts the Sales row AND flips the car to 'Sold' in a single transaction,
    so the two tables can never end up inconsistent with each other."""
    run_transaction([
        (
            """
            INSERT INTO Sales (CarID, CustomerID, StaffID, SaleDate, SalePrice, PaymentMethod)
            VALUES (%s, %s, %s, %s, %s, %s);
            """,
            (car_id, customer_id, staff_id, sale_date, sale_price, payment_method),
        ),
        (
            "UPDATE Cars SET Status = 'Sold' WHERE CarID = %s;",
            (car_id,),
        ),
    ])


# ---------- Use Case 4: Book a service ----------

def book_service(car_id, staff_id, service_date, service_type, service_cost, notes) -> int:
    return run_action(
        """
        INSERT INTO Services (CarID, StaffID, ServiceDate, ServiceType, ServiceCost, Notes)
        VALUES (%s, %s, %s, %s, %s, %s);
        """,
        (car_id, staff_id, service_date, service_type, service_cost, notes),
    )


# ---------- Use Case 5: Search stock ----------

def search_cars(make=None, fuel_type=None, status=None, max_price=None):
    sql = "SELECT CarID, Make, Model, Year, FuelType, Transmission, Price, Status FROM Cars WHERE 1=1"
    params = []
    if make:
        sql += " AND Make = %s"
        params.append(make)
    if fuel_type:
        sql += " AND FuelType = %s"
        params.append(fuel_type)
    if status:
        sql += " AND Status = %s"
        params.append(status)
    if max_price:
        sql += " AND Price <= %s"
        params.append(max_price)
    sql += " ORDER BY Price ASC;"
    return run_query(sql, tuple(params))


# ---------- Use Case 6: Update a car's price ----------

def update_car_price(car_id, new_price) -> int:
    return run_action(
        "UPDATE Cars SET Price = %s WHERE CarID = %s;",
        (new_price, car_id),
    )
