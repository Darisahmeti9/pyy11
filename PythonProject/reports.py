from database import get_connection
import pandas as pd

def monthly_bookings():
    """Get monthly booking statistics."""
    conn = get_connection()
    query = '''
        SELECT strftime('%Y-%m', check_in) as month,
               COUNT(*) as total_bookings,
               SUM(guests_count) as total_guests
        FROM bookings
        GROUP BY strftime('%Y-%m', check_in)
        ORDER BY month DESC
        LIMIT 12
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def monthly_income():
    """Get monthly income statistics."""
    conn = get_connection()
    query = '''
        SELECT strftime('%Y-%m', issued_date) as month,
               SUM(amount) as total_income,
               COUNT(*) as total_invoices
        FROM invoices
        WHERE status = 'Paid'
        GROUP BY strftime('%Y-%m', issued_date)
        ORDER BY month DESC
        LIMIT 12
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def room_occupancy():
    """Get room occupancy statistics."""
    conn = get_connection()
    query = '''
        SELECT r.room_type,
               COUNT(CASE WHEN r.status = 'Available' THEN 1 END) as available,
               COUNT(CASE WHEN r.status = 'Occupied' THEN 1 END) as occupied,
               COUNT(*) as total
        FROM rooms r
        GROUP BY r.room_type
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def booking_status_summary():
    """Get booking status summary."""
    conn = get_connection()
    query = '''
        SELECT status, COUNT(*) as count
        FROM bookings
        GROUP BY status
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def top_guests():
    """Get top guests by number of bookings."""
    conn = get_connection()
    query = '''
        SELECT g.full_name, g.email, COUNT(b.id) as total_bookings,
               SUM(b.total_amount) as total_spent
        FROM guests g
        LEFT JOIN bookings b ON g.id = b.guest_id
        GROUP BY g.id
        ORDER BY total_bookings DESC
        LIMIT 10
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def revenue_by_room_type():
    """Get revenue by room type."""
    conn = get_connection()
    query = '''
        SELECT r.room_type,
               COUNT(b.id) as total_bookings,
               SUM(b.total_amount) as total_revenue
        FROM rooms r
        LEFT JOIN bookings b ON r.id = b.room_id
        GROUP BY r.room_type
        ORDER BY total_revenue DESC
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def daily_bookings(days: int = 30):
    """Get daily booking trends for the last N days."""
    conn = get_connection()
    query = f'''
        SELECT date(check_in) as date,
               COUNT(*) as bookings
        FROM bookings
        WHERE check_in >= date('now', '-{days} days')
        GROUP BY date(check_in)
        ORDER BY date
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df
