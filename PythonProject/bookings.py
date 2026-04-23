from database import get_connection
from datetime import datetime

def book_room(guest_id: int, room_id: int, check_in: str, check_out: str,
              guests_count: int, special_request: str, payment_method: str):
    """Create a new booking."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Calculate total amount
    cursor.execute('SELECT price FROM rooms WHERE id = ?', (room_id,))
    room = cursor.fetchone()
    if room:
        check_in_date = datetime.strptime(check_in, '%Y-%m-%d')
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d')
        nights = (check_out_date - check_in_date).days
        total_amount = room['price'] * nights if nights > 0 else room['price']
    else:
        total_amount = 0
    
    try:
        cursor.execute('''
            INSERT INTO bookings (guest_id, room_id, check_in, check_out, guests_count, 
                                  special_request, payment_method, total_amount, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Confirmed')
        ''', (guest_id, room_id, check_in, check_out, guests_count, 
              special_request, payment_method, total_amount))
        
        # Update room status
        cursor.execute("UPDATE rooms SET status = 'Occupied' WHERE id = ?", (room_id,))
        
        booking_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return booking_id
    except Exception as e:
        print(f"Error creating booking: {e}")
        conn.close()
        return None

def get_all_bookings():
    """Get all bookings with guest and room details."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT b.*, g.full_name as guest_name, g.email as guest_email, 
               r.room_number, r.room_type, r.price as room_price
        FROM bookings b
        JOIN guests g ON b.guest_id = g.id
        JOIN rooms r ON b.room_id = r.id
        ORDER BY b.check_in DESC
    ''')
    bookings = cursor.fetchall()
    conn.close()
    return bookings

def get_booking_by_id(booking_id: int):
    """Get a booking by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT b.*, g.full_name as guest_name, g.email as guest_email, g.phone as guest_phone,
               r.room_number, r.room_type, r.price as room_price
        FROM bookings b
        JOIN guests g ON b.guest_id = g.id
        JOIN rooms r ON b.room_id = r.id
        WHERE b.id = ?
    ''', (booking_id,))
    booking = cursor.fetchone()
    conn.close()
    return booking

def get_bookings_by_guest(guest_id: int):
    """Get all bookings for a guest."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT b.*, r.room_number, r.room_type
        FROM bookings b
        JOIN rooms r ON b.room_id = r.id
        WHERE b.guest_id = ?
        ORDER BY b.check_in DESC
    ''', (guest_id,))
    bookings = cursor.fetchall()
    conn.close()
    return bookings

def update_booking_status(booking_id: int, status: str):
    """Update booking status."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE bookings SET status = ? WHERE id = ?', (status, booking_id))
    
    # If cancelled or completed, update room status
    if status in ['Cancelled', 'Completed']:
        cursor.execute('SELECT room_id FROM bookings WHERE id = ?', (booking_id,))
        booking = cursor.fetchone()
        if booking:
            cursor.execute("UPDATE rooms SET status = 'Available' WHERE id = ?", (booking['room_id'],))
    
    conn.commit()
    conn.close()

def cancel_booking(booking_id: int):
    """Cancel a booking."""
    update_booking_status(booking_id, 'Cancelled')

def complete_booking(booking_id: int):
    """Mark a booking as completed."""
    update_booking_status(booking_id, 'Completed')

def get_active_bookings():
    """Get all active (confirmed) bookings."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT b.*, g.full_name as guest_name, r.room_number, r.room_type
        FROM bookings b
        JOIN guests g ON b.guest_id = g.id
        JOIN rooms r ON b.room_id = r.id
        WHERE b.status = 'Confirmed'
        ORDER BY b.check_in
    ''')
    bookings = cursor.fetchall()
    conn.close()
    return bookings

def get_today_checkins():
    """Get all check-ins for today."""
    conn = get_connection()
    cursor = conn.cursor()
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute('''
        SELECT b.*, g.full_name as guest_name, r.room_number
        FROM bookings b
        JOIN guests g ON b.guest_id = g.id
        JOIN rooms r ON b.room_id = r.id
        WHERE b.check_in = ? AND b.status = 'Confirmed'
    ''', (today,))
    bookings = cursor.fetchall()
    conn.close()
    return bookings

def get_today_checkouts():
    """Get all check-outs for today."""
    conn = get_connection()
    cursor = conn.cursor()
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute('''
        SELECT b.*, g.full_name as guest_name, r.room_number
        FROM bookings b
        JOIN guests g ON b.guest_id = g.id
        JOIN rooms r ON b.room_id = r.id
        WHERE b.check_out = ? AND b.status = 'Confirmed'
    ''', (today,))
    bookings = cursor.fetchall()
    conn.close()
    return bookings
