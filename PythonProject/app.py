import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

from database import create_tables, get_connection
from auth import login_admin
from rooms import add_room, get_all_rooms, get_available_rooms, update_room_status, delete_room
from guests import add_guest, get_all_guests, delete_guest, search_guests
from bookings import book_room, get_all_bookings, update_booking_status, get_active_bookings
from invoices import create_invoice, get_all_invoices, mark_invoice_paid, get_pending_invoices, get_total_revenue
from reports import monthly_bookings, monthly_income, room_occupancy, top_guests, revenue_by_room_type

# Page configuration
st.set_page_config(
    page_title="Hotel Reservation System",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful styling
st.markdown("""
<style>
    /* Main container styling */
    .main {
        padding: 1rem;
    }
    
    /* Card styling */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .metric-card h3 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: bold;
    }
    
    .metric-card p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
        font-size: 1rem;
    }
    
    /* Status badges */
    .status-available {
        background-color: #10B981;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
    }
    
    .status-occupied {
        background-color: #EF4444;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
    }
    
    .status-confirmed {
        background-color: #3B82F6;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
    }
    
    /* Header styling */
    .page-header {
        background: linear-gradient(90deg, #1e3a5f 0%, #2d5a87 100%);
        padding: 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 2rem;
    }
    
    .page-header h1 {
        margin: 0;
        font-size: 2rem;
    }
    
    .page-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.8;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e3a5f 0%, #0f1f33 100%);
    }
    
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stButton button {
        color: white;
    }
    
    /* Form styling */
    .stTextInput input, .stNumberInput input, .stSelectbox select, .stTextArea textarea {
        border-radius: 8px;
        border: 1px solid #e2e8f0;
    }
    
    .stButton > button {
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    /* Table styling */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Login page styling */
    .login-container {
        max-width: 400px;
        margin: 4rem auto;
        padding: 2rem;
        background: white;
        border-radius: 16px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.1);
    }
    
    .login-header {
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .login-header h1 {
        color: #1e3a5f;
        font-size: 1.8rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database
create_tables()
conn = get_connection()

# Session state initialization
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# LOGIN PAGE
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 2rem 0;">
            <h1 style="color: #1e3a5f; font-size: 2.5rem;">Hotel Reservation System</h1>
            <p style="color: #64748b; font-size: 1.1rem;">Welcome back! Please login to continue.</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("login_form"):
            st.markdown("### Admin Login")
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
            with col_btn2:
                submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if username and password:
                    admin = login_admin(username, password)
                    if admin:
                        st.session_state.logged_in = True
                        st.success("Login successful! Redirecting...")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
                else:
                    st.warning("Please enter both username and password")
        
        st.markdown("""
        <div style="text-align: center; margin-top: 1rem; color: #94a3b8;">
            <small>Default credentials: admin / admin123</small>
        </div>
        """, unsafe_allow_html=True)

# MAIN APPLICATION
else:
    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 1rem;">
            <h2 style="color: white; margin: 0;">Hotel Manager</h2>
            <p style="color: rgba(255,255,255,0.7); margin: 0.5rem 0 0 0; font-size: 0.9rem;">Management Dashboard</p>
        </div>
        """, unsafe_allow_html=True)
        
        menu = st.selectbox(
            "Navigation",
            [
                "Dashboard",
                "Rooms",
                "Guests",
                "New Reservation",
                "Bookings",
                "Invoices",
                "Reports"
            ],
            label_visibility="collapsed"
        )
        
        st.markdown("<br>" * 3, unsafe_allow_html=True)
        
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.rerun()

    # DASHBOARD
    if menu == "Dashboard":
        st.markdown("""
        <div class="page-header">
            <h1>Dashboard Overview</h1>
            <p>Welcome to your hotel management dashboard</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Metrics
        rooms_df = pd.read_sql_query("SELECT * FROM rooms", conn)
        guests_df = pd.read_sql_query("SELECT * FROM guests", conn)
        bookings_df = pd.read_sql_query("SELECT * FROM bookings", conn)
        
        available_rooms = len(rooms_df[rooms_df['status'] == 'Available']) if not rooms_df.empty else 0
        total_rooms = len(rooms_df)
        total_guests = len(guests_df)
        active_bookings = len(bookings_df[bookings_df['status'] == 'Confirmed']) if not bookings_df.empty else 0
        total_revenue = get_total_revenue()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(label="Total Rooms", value=total_rooms, delta=f"{available_rooms} available")
        with col2:
            st.metric(label="Total Guests", value=total_guests)
        with col3:
            st.metric(label="Active Bookings", value=active_bookings)
        with col4:
            st.metric(label="Total Revenue", value=f"${total_revenue:,.2f}")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Room Occupancy Chart
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Room Status")
            if not rooms_df.empty:
                status_counts = rooms_df['status'].value_counts()
                st.bar_chart(status_counts)
            else:
                st.info("No rooms data available")
        
        with col2:
            st.subheader("Recent Bookings")
            if not bookings_df.empty:
                recent_bookings = pd.read_sql_query("""
                    SELECT b.id, g.full_name as guest, r.room_number as room, 
                           b.check_in, b.check_out, b.status
                    FROM bookings b
                    JOIN guests g ON b.guest_id = g.id
                    JOIN rooms r ON b.room_id = r.id
                    ORDER BY b.created_at DESC
                    LIMIT 5
                """, conn)
                st.dataframe(recent_bookings, use_container_width=True, hide_index=True)
            else:
                st.info("No bookings yet")

    # ROOMS
    elif menu == "Rooms":
        st.markdown("""
        <div class="page-header">
            <h1>Room Management</h1>
            <p>Add, edit, and manage hotel rooms</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["View Rooms", "Add New Room"])
        
        with tab1:
            rooms_df = pd.read_sql_query("SELECT * FROM rooms ORDER BY room_number", conn)
            if not rooms_df.empty:
                st.dataframe(
                    rooms_df[['id', 'room_number', 'room_type', 'price', 'status', 'capacity', 'floor']],
                    use_container_width=True,
                    hide_index=True
                )
                
                st.subheader("Update Room Status")
                col1, col2, col3 = st.columns(3)
                with col1:
                    room_to_update = st.selectbox("Select Room", rooms_df['room_number'].tolist())
                with col2:
                    new_status = st.selectbox("New Status", ["Available", "Occupied", "Maintenance"])
                with col3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Update Status"):
                        room_id = rooms_df[rooms_df['room_number'] == room_to_update]['id'].values[0]
                        update_room_status(room_id, new_status)
                        st.success(f"Room {room_to_update} status updated to {new_status}")
                        st.rerun()
            else:
                st.info("No rooms available. Add some rooms to get started!")
        
        with tab2:
            with st.form("add_room_form"):
                col1, col2 = st.columns(2)
                with col1:
                    room_number = st.text_input("Room Number*", placeholder="e.g., 101")
                    room_type = st.selectbox("Room Type*", ["Standard", "Deluxe", "Suite", "Presidential"])
                    price = st.number_input("Price per Night ($)*", min_value=0.0, step=10.0)
                with col2:
                    capacity = st.number_input("Capacity*", min_value=1, max_value=10, value=2)
                    floor = st.number_input("Floor*", min_value=1, max_value=50, value=1)
                    status = st.selectbox("Initial Status", ["Available", "Maintenance"])
                
                description = st.text_area("Description", placeholder="Room description...")
                
                if st.form_submit_button("Add Room", use_container_width=True):
                    if room_number and room_type and price > 0:
                        result = add_room(room_number, room_type, price, status, capacity, floor, description, "")
                        if result:
                            st.success(f"Room {room_number} added successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to add room. Room number might already exist.")
                    else:
                        st.warning("Please fill in all required fields")

    # GUESTS
    elif menu == "Guests":
        st.markdown("""
        <div class="page-header">
            <h1>Guest Management</h1>
            <p>Manage your hotel guests</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["View Guests", "Add New Guest"])
        
        with tab1:
            search = st.text_input("Search Guests", placeholder="Search by name, email, or phone...")
            
            if search:
                guests = search_guests(search)
                if guests:
                    guests_df = pd.DataFrame([dict(g) for g in guests])
                else:
                    guests_df = pd.DataFrame()
            else:
                guests_df = pd.read_sql_query("SELECT * FROM guests ORDER BY full_name", conn)
            
            if not guests_df.empty:
                st.dataframe(
                    guests_df[['id', 'full_name', 'email', 'phone', 'nationality']],
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No guests found")
        
        with tab2:
            with st.form("add_guest_form"):
                col1, col2 = st.columns(2)
                with col1:
                    full_name = st.text_input("Full Name*", placeholder="John Doe")
                    email = st.text_input("Email*", placeholder="john@example.com")
                    phone = st.text_input("Phone", placeholder="+1 234 567 8900")
                with col2:
                    passport = st.text_input("Passport/ID", placeholder="AB123456")
                    nationality = st.text_input("Nationality", placeholder="United States")
                    address = st.text_input("Address", placeholder="123 Main St, City")
                
                if st.form_submit_button("Add Guest", use_container_width=True):
                    if full_name and email:
                        guest_id = add_guest(full_name, phone, email, passport, address, nationality)
                        if guest_id:
                            st.success(f"Guest {full_name} added successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to add guest. Email might already exist.")
                    else:
                        st.warning("Please fill in name and email")

    # NEW RESERVATION
    elif menu == "New Reservation":
        st.markdown("""
        <div class="page-header">
            <h1>Create New Reservation</h1>
            <p>Book a room for a guest</p>
        </div>
        """, unsafe_allow_html=True)
        
        guests_df = pd.read_sql_query("SELECT * FROM guests", conn)
        rooms_df = pd.read_sql_query("SELECT * FROM rooms WHERE status='Available'", conn)
        
        if guests_df.empty:
            st.warning("No guests registered. Please add guests first.")
        elif rooms_df.empty:
            st.warning("No rooms available. All rooms are currently occupied.")
        else:
            with st.form("booking_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Guest Information")
                    guest_options = {f"{row['full_name']} ({row['email']})": row['id'] for _, row in guests_df.iterrows()}
                    selected_guest = st.selectbox("Select Guest*", list(guest_options.keys()))
                    guest_id = guest_options[selected_guest]
                    
                    check_in = st.date_input("Check-in Date*", min_value=datetime.today())
                    check_out = st.date_input("Check-out Date*", min_value=datetime.today() + timedelta(days=1))
                
                with col2:
                    st.subheader("Room Selection")
                    room_options = {f"Room {row['room_number']} - {row['room_type']} (${row['price']}/night)": row['id'] for _, row in rooms_df.iterrows()}
                    selected_room = st.selectbox("Select Room*", list(room_options.keys()))
                    room_id = room_options[selected_room]
                    
                    guests_count = st.number_input("Number of Guests*", min_value=1, max_value=10, value=1)
                    payment_method = st.selectbox("Payment Method", ["Credit Card", "Debit Card", "Cash", "Bank Transfer"])
                
                special_request = st.text_area("Special Requests", placeholder="Any special requirements...")
                
                # Calculate price preview
                selected_room_data = rooms_df[rooms_df['id'] == room_id].iloc[0]
                nights = (check_out - check_in).days
                total_price = selected_room_data['price'] * nights if nights > 0 else selected_room_data['price']
                
                st.markdown(f"""
                <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; margin: 1rem 0;">
                    <h4 style="margin: 0;">Booking Summary</h4>
                    <p style="margin: 0.5rem 0;"><strong>Room:</strong> {selected_room_data['room_type']} - Room {selected_room_data['room_number']}</p>
                    <p style="margin: 0.5rem 0;"><strong>Duration:</strong> {nights} night(s)</p>
                    <p style="margin: 0.5rem 0;"><strong>Rate:</strong> ${selected_room_data['price']}/night</p>
                    <h3 style="margin: 0.5rem 0; color: #1e3a5f;">Total: ${total_price:,.2f}</h3>
                </div>
                """, unsafe_allow_html=True)
                
                if st.form_submit_button("Create Reservation", use_container_width=True):
                    if check_out > check_in:
                        booking_id = book_room(
                            guest_id, room_id,
                            str(check_in), str(check_out),
                            guests_count, special_request, payment_method
                        )
                        if booking_id:
                            # Create invoice
                            create_invoice(booking_id, total_price)
                            st.success(f"Reservation created successfully! Booking ID: {booking_id}")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("Failed to create reservation")
                    else:
                        st.error("Check-out date must be after check-in date")

    # BOOKINGS
    elif menu == "Bookings":
        st.markdown("""
        <div class="page-header">
            <h1>Booking Management</h1>
            <p>View and manage all reservations</p>
        </div>
        """, unsafe_allow_html=True)
        
        bookings_df = pd.read_sql_query("""
            SELECT b.id, g.full_name as guest, r.room_number as room, r.room_type,
                   b.check_in, b.check_out, b.guests_count, b.total_amount, b.status
            FROM bookings b
            JOIN guests g ON b.guest_id = g.id
            JOIN rooms r ON b.room_id = r.id
            ORDER BY b.check_in DESC
        """, conn)
        
        if not bookings_df.empty:
            # Filter by status
            status_filter = st.selectbox("Filter by Status", ["All", "Confirmed", "Completed", "Cancelled"])
            
            if status_filter != "All":
                filtered_df = bookings_df[bookings_df['status'] == status_filter]
            else:
                filtered_df = bookings_df
            
            st.dataframe(filtered_df, use_container_width=True, hide_index=True)
            
            st.subheader("Update Booking Status")
            col1, col2, col3 = st.columns(3)
            with col1:
                booking_to_update = st.selectbox("Select Booking ID", bookings_df['id'].tolist())
            with col2:
                new_booking_status = st.selectbox("New Status", ["Confirmed", "Completed", "Cancelled"])
            with col3:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Update Booking"):
                    update_booking_status(booking_to_update, new_booking_status)
                    st.success(f"Booking {booking_to_update} updated to {new_booking_status}")
                    st.rerun()
        else:
            st.info("No bookings found")

    # INVOICES
    elif menu == "Invoices":
        st.markdown("""
        <div class="page-header">
            <h1>Invoice Management</h1>
            <p>View and manage invoices</p>
        </div>
        """, unsafe_allow_html=True)
        
        invoices_df = pd.read_sql_query("""
            SELECT i.id, g.full_name as guest, r.room_number as room,
                   b.check_in, b.check_out, i.amount, i.status, i.issued_date
            FROM invoices i
            JOIN bookings b ON i.booking_id = b.id
            JOIN guests g ON b.guest_id = g.id
            JOIN rooms r ON b.room_id = r.id
            ORDER BY i.issued_date DESC
        """, conn)
        
        if not invoices_df.empty:
            # Summary metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                pending = len(invoices_df[invoices_df['status'] == 'Pending'])
                st.metric("Pending Invoices", pending)
            with col2:
                paid = len(invoices_df[invoices_df['status'] == 'Paid'])
                st.metric("Paid Invoices", paid)
            with col3:
                total = invoices_df[invoices_df['status'] == 'Paid']['amount'].sum()
                st.metric("Total Collected", f"${total:,.2f}")
            
            st.dataframe(invoices_df, use_container_width=True, hide_index=True)
            
            # Mark as paid
            pending_invoices = invoices_df[invoices_df['status'] == 'Pending']
            if not pending_invoices.empty:
                st.subheader("Mark Invoice as Paid")
                col1, col2 = st.columns(2)
                with col1:
                    invoice_to_pay = st.selectbox("Select Invoice ID", pending_invoices['id'].tolist())
                with col2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Mark as Paid"):
                        mark_invoice_paid(invoice_to_pay)
                        st.success(f"Invoice {invoice_to_pay} marked as paid")
                        st.rerun()
        else:
            st.info("No invoices found")

    # REPORTS
    elif menu == "Reports":
        st.markdown("""
        <div class="page-header">
            <h1>Reports & Analytics</h1>
            <p>View business insights and statistics</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["Bookings Report", "Revenue Report", "Top Guests"])
        
        with tab1:
            st.subheader("Monthly Bookings")
            bookings_report = monthly_bookings()
            if not bookings_report.empty:
                st.bar_chart(bookings_report.set_index('month')['total_bookings'])
                st.dataframe(bookings_report, use_container_width=True, hide_index=True)
            else:
                st.info("No booking data available")
            
            st.subheader("Room Occupancy by Type")
            occupancy = room_occupancy()
            if not occupancy.empty:
                st.dataframe(occupancy, use_container_width=True, hide_index=True)
            else:
                st.info("No occupancy data available")
        
        with tab2:
            st.subheader("Monthly Income")
            income_report = monthly_income()
            if not income_report.empty:
                st.bar_chart(income_report.set_index('month')['total_income'])
                st.dataframe(income_report, use_container_width=True, hide_index=True)
            else:
                st.info("No income data available")
            
            st.subheader("Revenue by Room Type")
            revenue_report = revenue_by_room_type()
            if not revenue_report.empty:
                st.dataframe(revenue_report, use_container_width=True, hide_index=True)
            else:
                st.info("No revenue data available")
        
        with tab3:
            st.subheader("Top Guests by Bookings")
            top_guests_report = top_guests()
            if not top_guests_report.empty:
                st.dataframe(top_guests_report, use_container_width=True, hide_index=True)
            else:
                st.info("No guest data available")
