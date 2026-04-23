import streamlit as st
import pandas as pd

from database import create_tables, get_connection
from auth import login_admin
from rooms import add_room
from guests import add_guest
from bookings import book_room
from invoices import create_invoice
from reports import monthly_bookings, monthly_income

create_tables()
conn = get_connection()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# LOGIN
if not st.session_state.logged_in:
    st.title("Admin Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        admin = login_admin(username, password)

        if admin:
            st.session_state.logged_in = True
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid username or password")

# MAIN APP
else:
    st.title("Hotel Management System")

    menu = st.sidebar.selectbox(
        "Menu",
        [
            "Dashboard",
            "Rooms",
            "Guests",
            "Bookings",
            "Invoices",
            "Reports"
        ]
    )

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # DASHBOARD
    if menu == "Dashboard":
        st.header("Dashboard")
        rooms = pd.read_sql_query("SELECT * FROM rooms", conn)
        guests = pd.read_sql_query("SELECT * FROM guests", conn)
        bookings = pd.read_sql_query("SELECT * FROM bookings", conn)
        invoices = pd.read_sql_query("SELECT * FROM invoices", conn)

        st.write("Total Rooms:", len(rooms))
        st.write("Total Guests:", len(guests))
        st.write("Active Bookings:", len(bookings))
        st.write("Total Invoices:", len(invoices))

    # ROOMS
    elif menu == "Rooms":
        st.header("Rooms")

        room_number = st.text_input("Room Number")
        room_type = st.text_input("Room Type")
        price = st.number_input("Price")
        capacity = st.number_input("Capacity", min_value=1)
        floor = st.number_input("Floor", min_value=1)
        description = st.text_area("Description")
        image = st.text_input("Image URL")

        if st.button("Add Room"):
            add_room(
                room_number,
                room_type,
                price,
                "Available",
                capacity,
                floor,
                description,
                image
            )
            st.success("Room added successfully")

        rooms = pd.read_sql_query("SELECT * FROM rooms", conn)
        st.dataframe(rooms)

    # GUESTS
    elif menu == "Guests":
        st.header("Guests")

        name = st.text_input("Full Name")
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        passport = st.text_input("Passport")
        address = st.text_input("Address")
        nationality = st.text_input("Nationality")

        if st.button("Add Guest"):
            add_guest(name, phone, email, passport, address, nationality)
            st.success("Guest added successfully")

        guests = pd.read_sql_query("SELECT * FROM guests", conn)
        st.dataframe(guests)

    # BOOKINGS
    elif menu == "Bookings":
        st.header("Bookings")

        guests = pd.read_sql_query("SELECT * FROM guests", conn)
        rooms = pd.read_sql_query("SELECT * FROM rooms WHERE status='Available'", conn)

        if not guests.empty and not rooms.empty:
            guest_id = st.selectbox("Guest ID", guests["id"])
            room_id = st.selectbox("Room ID", rooms["id"])
            check_in = st.date_input("Check In")
            check_out = st.date_input("Check Out")
            guests_count = st.number_input("Number of Guests", min_value=1)
            request = st.text_area("Special Request")
            payment = st.selectbox("Payment Method", ["Cash", "Card"])

            if st.button("Book Room"):
                book_room(
                    guest_id,
                    room_id,
                    str(check_in),
                    str(check_out),
                    guests_count,
                    request,
                    payment
                )
                st.success("Room booked successfully")

        bookings = pd.read_sql_query("SELECT * FROM bookings", conn)
        st.dataframe(bookings)

    # INVOICES
    elif menu == "Invoices":
        st.header("Invoices")
        invoices = pd.read_sql_query("SELECT * FROM invoices", conn)
        st.dataframe(invoices)

    # REPORTS
    elif menu == "Reports":
        st.header("Reports")

        st.subheader("Monthly Bookings")
        st.dataframe(monthly_bookings())

        st.subheader("Monthly Income")
        st.dataframe(monthly_income())