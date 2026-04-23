from database import get_connection
from datetime import datetime

def create_invoice(booking_id: int, amount: float):
    """Create a new invoice for a booking."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO invoices (booking_id, amount, status, issued_date)
            VALUES (?, ?, 'Pending', ?)
        ''', (booking_id, amount, datetime.now().strftime('%Y-%m-%d')))
        invoice_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return invoice_id
    except Exception as e:
        print(f"Error creating invoice: {e}")
        conn.close()
        return None

def get_all_invoices():
    """Get all invoices with booking details."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.*, b.check_in, b.check_out, g.full_name as guest_name, 
               r.room_number, r.room_type
        FROM invoices i
        JOIN bookings b ON i.booking_id = b.id
        JOIN guests g ON b.guest_id = g.id
        JOIN rooms r ON b.room_id = r.id
        ORDER BY i.issued_date DESC
    ''')
    invoices = cursor.fetchall()
    conn.close()
    return invoices

def get_invoice_by_id(invoice_id: int):
    """Get an invoice by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.*, b.check_in, b.check_out, b.guests_count, b.special_request,
               g.full_name as guest_name, g.email as guest_email, g.phone as guest_phone,
               r.room_number, r.room_type, r.price as room_price
        FROM invoices i
        JOIN bookings b ON i.booking_id = b.id
        JOIN guests g ON b.guest_id = g.id
        JOIN rooms r ON b.room_id = r.id
        WHERE i.id = ?
    ''', (invoice_id,))
    invoice = cursor.fetchone()
    conn.close()
    return invoice

def get_invoices_by_booking(booking_id: int):
    """Get all invoices for a booking."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM invoices WHERE booking_id = ?', (booking_id,))
    invoices = cursor.fetchall()
    conn.close()
    return invoices

def mark_invoice_paid(invoice_id: int):
    """Mark an invoice as paid."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE invoices SET status = 'Paid', paid_date = ? WHERE id = ?
    ''', (datetime.now().strftime('%Y-%m-%d'), invoice_id))
    conn.commit()
    conn.close()

def get_pending_invoices():
    """Get all pending invoices."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.*, g.full_name as guest_name, r.room_number
        FROM invoices i
        JOIN bookings b ON i.booking_id = b.id
        JOIN guests g ON b.guest_id = g.id
        JOIN rooms r ON b.room_id = r.id
        WHERE i.status = 'Pending'
        ORDER BY i.issued_date
    ''')
    invoices = cursor.fetchall()
    conn.close()
    return invoices

def get_total_revenue():
    """Get total revenue from paid invoices."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) as total FROM invoices WHERE status = 'Paid'")
    result = cursor.fetchone()
    conn.close()
    return result['total'] if result['total'] else 0
