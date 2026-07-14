"""
app.py
Single Responsibility: UI orchestration only. Delegates all data access to
database.py / queries.py / use_cases.py: this file should never contain
raw SQL.
"""
import datetime

import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_option_menu import option_menu
import use_cases
from config import APP_ICON, APP_TITLE
from database import run_query, test_connection
from queries import QUERIES, run_query_def
from styles import hero, inject_custom_css, metric_card, team_ribbon

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")
inject_custom_css()

team_ribbon([
    "Muhammad Farhan (B01837299) - Team Lead",
    "Minal Khurshid (B01849870) - Member",
    "Kalyan Yadav Podatharapu (B01849023) - Member",
    "Shalih (B01848952) - Member",
])

FUEL_TYPES = ["Petrol", "Diesel", "Hybrid", "Electric"]
TRANSMISSIONS = ["Manual", "Automatic"]
PAYMENT_METHODS = ["Cash", "Card", "Finance", "Bank Transfer"]
SERVICE_TYPES = [
    "Oil Change", "MOT Test", "Brake Replacement", "Tyre Replacement",
    "Full Service", "Battery Replacement", "Air Conditioning Regas",
    "Wheel Alignment", "Clutch Repair", "Timing Belt Replacement",
    "Suspension Check", "Exhaust Repair",
]

TABLES = {
    "Cars": "SELECT * FROM Cars ORDER BY CarID;",
    "Customers": "SELECT * FROM Customers ORDER BY CustomerID;",
    "Staff": "SELECT * FROM Staff ORDER BY StaffID;",
    "Sales": "SELECT * FROM Sales ORDER BY SaleID;",
    "Services": "SELECT * FROM Services ORDER BY ServiceID;",
}


# ----------------------------------------------------------------------
# Sidebar navigation
# ----------------------------------------------------------------------
with st.sidebar:
    st.markdown("### DriveSmart Motors")
    ok, info = test_connection()
    if ok:
        st.success("Database connected")
    else:
        st.error(f"Database connection failed: {info}")

    page = option_menu(
        menu_title=None,
        options=["Dashboard", "Tables", "Queries", "Use Cases"],
        default_index=0,
        styles={
            "container": {"padding": "0", "background-color": "transparent"},
            "icon": {"display": "none"},
            "nav-link": {"font-size": "15px", "text-align": "left", "margin": "2px"},
        },
    )
    st.caption("Task 6 | Database Application | DriveSmart Motors Ltd")


# ----------------------------------------------------------------------
# Page: Dashboard
# ----------------------------------------------------------------------
if page == "Dashboard":
    hero(
        "DriveSmart Motors Dealer Management System",
        "Live overview of stock, customers, staff and sales performance.",
    )

    total_cars = run_query("SELECT COUNT(*) AS n FROM Cars;").iloc[0]["n"]
    available_cars = run_query("SELECT COUNT(*) AS n FROM Cars WHERE Status='Available';").iloc[0]["n"]
    total_customers = run_query("SELECT COUNT(*) AS n FROM Customers;").iloc[0]["n"]
    total_staff = run_query("SELECT COUNT(*) AS n FROM Staff;").iloc[0]["n"]
    revenue_row = run_query("SELECT COALESCE(SUM(SalePrice),0) AS r, COUNT(*) AS c FROM Sales;").iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        metric_card("Total Cars", str(total_cars))
    with c2:
        metric_card("Available Cars", str(available_cars))
    with c3:
        metric_card("Customers", str(total_customers))
    with c4:
        metric_card("Staff", str(total_staff))
    with c5:
        metric_card("Total Revenue", f"£{revenue_row['r']:,.0f}")

    st.write("")
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Top Selling Makes")
        makes_df = run_query(
            """
            SELECT c.Make, COUNT(*) AS UnitsSold, SUM(s.SalePrice) AS Revenue
            FROM Sales s JOIN Cars c ON s.CarID = c.CarID
            GROUP BY c.Make ORDER BY Revenue DESC;
            """
        )
        if not makes_df.empty:
            fig = px.bar(makes_df, x="make", y="revenue", color="make",
                         labels={"make": "Make", "revenue": "Revenue (£)"})
            fig.update_layout(showlegend=False, height=350,
                               margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("No sales recorded yet.")

    with col_right:
        st.subheader("Monthly Revenue Trend")
        trend_df = run_query(
            """
            SELECT TO_CHAR(SaleDate, 'YYYY-MM') AS SaleMonth, SUM(SalePrice) AS Revenue
            FROM Sales GROUP BY TO_CHAR(SaleDate, 'YYYY-MM') ORDER BY SaleMonth;
            """
        )
        if not trend_df.empty:
            fig2 = px.line(trend_df, x="salemonth", y="revenue", markers=True,
                            labels={"salemonth": "Month", "revenue": "Revenue (£)"})
            fig2.update_layout(height=350, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig2, width="stretch")
        else:
            st.info("No sales recorded yet.")


# ----------------------------------------------------------------------
# Page: Tables  (Task 6b: View data in tables)
# ----------------------------------------------------------------------
elif page == "Tables":
    hero("Browse Database Tables", "Read-only view of every table in the schema.")

    table_name = st.selectbox("Select a table", list(TABLES.keys()))
    df = run_query(TABLES[table_name])

    if table_name == "Cars" and not df.empty:
        df_display = df.copy()
        df_display["status"] = df_display["status"].apply(
            lambda s: "Available" if s == "Available" else "Sold"
        )
    else:
        df_display = df

    st.caption(f"{len(df)} record(s) in **{table_name}**")
    st.dataframe(df_display, width="stretch", hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download as CSV", csv, f"{table_name.lower()}.csv", "text/csv")


# ----------------------------------------------------------------------
# Page: Queries  (Task 6c: Run all Task 5 queries)
# ----------------------------------------------------------------------
elif page == "Queries":
    hero("Run Task 5 Queries", "All 15 queries from the coursework, executed live.")

    category_filter = st.radio(
        "Filter", ["All", "Required", "Additional"], horizontal=True
    )
    visible = [q for q in QUERIES if category_filter in ("All", q.category)]

    titles = [f"{q.title}  ·  {q.category}" for q in visible]
    choice_idx = st.selectbox("Choose a query to run", range(len(visible)),
                               format_func=lambda i: titles[i])
    qdef = visible[choice_idx]

    st.info(qdef.explanation)

    param_value = None
    if qdef.needs_param == "car_id":
        cars_lookup = use_cases.list_all_cars()
        car_options = {f"#{row.carid}: {row.make} {row.model}": row.carid for row in cars_lookup.itertuples()}
        chosen = st.selectbox("Choose a car", list(car_options.keys()))
        param_value = car_options[chosen]

    with st.expander("View SQL"):
        st.code(qdef.sql.strip(), language="sql")

    if st.button("Run Query", type="primary"):
        result_df = run_query_def(qdef, param_value)
        if result_df.empty:
            st.warning("Query executed successfully: no rows returned.")
        else:
            st.success(f"{len(result_df)} row(s) returned.")
            st.dataframe(result_df, width="stretch", hide_index=True)


# ----------------------------------------------------------------------
# Page: Use Cases  (Task 6a: Run use cases for the system)
# ----------------------------------------------------------------------
elif page == "Use Cases":
    hero("Run a Use Case", "Real dealership operations, backed by live database transactions.")

    uc_tabs = st.tabs([
        "Add Customer", "Add Car", "Register Sale",
        "Book Service", "Search Stock", "Update Price",
    ])

    # --- Use Case 1: Add Customer ---
    with uc_tabs[0]:
        st.subheader("Add a New Customer")
        with st.form("add_customer_form"):
            col1, col2 = st.columns(2)
            first_name = col1.text_input("First Name")
            last_name = col2.text_input("Last Name")
            address = st.text_input("Address")
            col3, col4 = st.columns(2)
            city = col3.text_input("City")
            postcode = col4.text_input("Postcode")
            col5, col6 = st.columns(2)
            phone = col5.text_input("Phone")
            email = col6.text_input("Email")
            submitted = st.form_submit_button("Add Customer", type="primary")
            if submitted:
                if not (first_name and last_name and phone and email):
                    st.error("First name, last name, phone and email are required.")
                else:
                    try:
                        use_cases.add_customer(first_name, last_name, address, city, postcode, phone, email)
                        st.success(f"Customer '{first_name} {last_name}' added successfully.")
                        st.cache_data.clear()
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Could not add customer: {exc}")

    # --- Use Case 2: Add Car ---
    with uc_tabs[1]:
        st.subheader("Add a New Car to Stock")
        with st.form("add_car_form"):
            col1, col2 = st.columns(2)
            make = col1.text_input("Make")
            model = col2.text_input("Model")
            col3, col4, col5 = st.columns(3)
            year = col3.number_input("Year", min_value=1980, max_value=2027, value=2023)
            colour = col4.text_input("Colour")
            mileage = col5.number_input("Mileage", min_value=0, value=0)
            col6, col7, col8 = st.columns(3)
            fuel_type = col6.selectbox("Fuel Type", FUEL_TYPES)
            transmission = col7.selectbox("Transmission", TRANSMISSIONS)
            price = col8.number_input("Price (£)", min_value=0.0, value=10000.0, step=100.0)
            purchase_date = st.date_input("Purchase Date", value=datetime.date.today())
            submitted = st.form_submit_button("Add Car", type="primary")
            if submitted:
                if not (make and model):
                    st.error("Make and model are required.")
                else:
                    try:
                        use_cases.add_car(make, model, int(year), colour, int(mileage),
                                           fuel_type, transmission, float(price), purchase_date)
                        st.success(f"{make} {model} added to stock as Available.")
                        st.cache_data.clear()
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Could not add car: {exc}")

    # --- Use Case 3: Register Sale ---
    with uc_tabs[2]:
        st.subheader("Register a Sale")
        available_cars = use_cases.list_available_cars()
        customers = use_cases.list_customers()
        staff = use_cases.list_staff()

        if available_cars.empty:
            st.warning("No cars are currently Available to sell.")
        else:
            with st.form("register_sale_form"):
                car_map = {
                    f"#{r.carid}: {r.make} {r.model} (£{r.price:,.0f})": r.carid
                    for r in available_cars.itertuples()
                }
                cust_map = {f"#{r.customerid}: {r.name}": r.customerid for r in customers.itertuples()}
                staff_map = {f"#{r.staffid}: {r.name} ({r.jobtitle})": r.staffid for r in staff.itertuples()}

                car_choice = st.selectbox("Car", list(car_map.keys()))
                col1, col2 = st.columns(2)
                cust_choice = col1.selectbox("Customer", list(cust_map.keys()))
                staff_choice = col2.selectbox("Staff Member", list(staff_map.keys()))

                col3, col4, col5 = st.columns(3)
                sale_date = col3.date_input("Sale Date", value=datetime.date.today())
                sale_price = col4.number_input("Sale Price (£)", min_value=0.0, value=0.0, step=100.0)
                payment_method = col5.selectbox("Payment Method", PAYMENT_METHODS)

                submitted = st.form_submit_button("Register Sale", type="primary")
                if submitted:
                    try:
                        use_cases.register_sale(
                            car_map[car_choice], cust_map[cust_choice], staff_map[staff_choice],
                            sale_date, float(sale_price), payment_method,
                        )
                        st.success("Sale registered: the car has been marked Sold.")
                        st.cache_data.clear()
                    except Exception as exc:  # noqa: BLE001
                        st.error(f"Could not register sale: {exc}")

    # --- Use Case 4: Book Service ---
    with uc_tabs[3]:
        st.subheader("Book a Service")
        all_cars = use_cases.list_all_cars()
        staff = use_cases.list_staff()
        with st.form("book_service_form"):
            car_map = {f"#{r.carid}: {r.make} {r.model}": r.carid for r in all_cars.itertuples()}
            staff_map = {f"#{r.staffid}: {r.name} ({r.jobtitle})": r.staffid for r in staff.itertuples()}

            col1, col2 = st.columns(2)
            car_choice = col1.selectbox("Car", list(car_map.keys()))
            staff_choice = col2.selectbox("Staff Member", list(staff_map.keys()))

            col3, col4, col5 = st.columns(3)
            service_date = col3.date_input("Service Date", value=datetime.date.today())
            service_type = col4.selectbox("Service Type", SERVICE_TYPES)
            service_cost = col5.number_input("Cost (£)", min_value=0.0, value=50.0, step=5.0)
            notes = st.text_area("Notes", placeholder="Optional remarks about the service")

            submitted = st.form_submit_button("Book Service", type="primary")
            if submitted:
                try:
                    use_cases.book_service(car_map[car_choice], staff_map[staff_choice],
                                            service_date, service_type, float(service_cost), notes)
                    st.success("Service booked and logged successfully.")
                    st.cache_data.clear()
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Could not book service: {exc}")

    # --- Use Case 5: Search Stock ---
    with uc_tabs[4]:
        st.subheader("Search Stock")
        col1, col2, col3, col4 = st.columns(4)
        makes = run_query("SELECT DISTINCT Make FROM Cars ORDER BY Make;")["make"].tolist()
        make_filter = col1.selectbox("Make", ["Any"] + makes)
        fuel_filter = col2.selectbox("Fuel Type", ["Any"] + FUEL_TYPES)
        status_filter = col3.selectbox("Status", ["Any", "Available", "Sold"])
        max_price = col4.number_input("Max Price (£)", min_value=0.0, value=0.0, step=500.0)

        if st.button("Search", type="primary"):
            results = use_cases.search_cars(
                make=None if make_filter == "Any" else make_filter,
                fuel_type=None if fuel_filter == "Any" else fuel_filter,
                status=None if status_filter == "Any" else status_filter,
                max_price=None if max_price == 0 else max_price,
            )
            st.write(f"**{len(results)}** matching car(s):")
            st.dataframe(results, width="stretch", hide_index=True)

    # --- Use Case 6: Update Price ---
    with uc_tabs[5]:
        st.subheader("Update a Car's Price")
        all_cars_price = run_query("SELECT CarID, Make, Model, Price FROM Cars ORDER BY CarID;")
        with st.form("update_price_form"):
            car_map = {
                f"#{r.carid}: {r.make} {r.model} (currently £{r.price:,.0f})": (r.carid, r.price)
                for r in all_cars_price.itertuples()
            }
            car_choice = st.selectbox("Car", list(car_map.keys()))
            new_price = st.number_input("New Price (£)", min_value=0.0,
                                         value=float(car_map[car_choice][1]), step=100.0)
            submitted = st.form_submit_button("Update Price", type="primary")
            if submitted:
                try:
                    use_cases.update_car_price(car_map[car_choice][0], float(new_price))
                    st.success("Price updated successfully.")
                    st.cache_data.clear()
                except Exception as exc:  # noqa: BLE001
                    st.error(f"Could not update price: {exc}")
