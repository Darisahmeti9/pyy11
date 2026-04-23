from database import get_connection

def add_guest(full_name: str, phone: str, email: str, passport: str, 
              address: str, nationality: str):
    """Add a new guest to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO guests (full_name, phone, email, passport, address, nationality)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (full_name, phone, email, passport, address, nationality))
        conn.commit()
        guest_id = cursor.lastrowid
        conn.close()
        return guest_id
    except Exception as e:
        print(f"Error adding guest: {e}")
        conn.close()
        return None

def get_all_guests():
    """Get all guests."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM guests ORDER BY full_name')
    guests = cursor.fetchall()
    conn.close()
    return guests

def get_guest_by_id(guest_id: int):
    """Get a guest by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM guests WHERE id = ?', (guest_id,))
    guest = cursor.fetchone()
    conn.close()
    return guest

def get_guest_by_email(email: str):
    """Get a guest by email."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM guests WHERE email = ?', (email,))
    guest = cursor.fetchone()
    conn.close()
    return guest

def update_guest(guest_id: int, full_name: str, phone: str, email: str,
                 passport: str, address: str, nationality: str):
    """Update a guest's details."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE guests 
        SET full_name = ?, phone = ?, email = ?, passport = ?, address = ?, nationality = ?
        WHERE id = ?
    ''', (full_name, phone, email, passport, address, nationality, guest_id))
    conn.commit()
    conn.close()

def delete_guest(guest_id: int):
    """Delete a guest."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM guests WHERE id = ?', (guest_id,))
    conn.commit()
    conn.close()

def search_guests(search_term: str):
    """Search guests by name, email, or phone."""
    conn = get_connection()
    cursor = conn.cursor()
    search_pattern = f'%{search_term}%'
    cursor.execute('''
        SELECT * FROM guests 
        WHERE full_name LIKE ? OR email LIKE ? OR phone LIKE ?
        ORDER BY full_name
    ''', (search_pattern, search_pattern, search_pattern))
    guests = cursor.fetchall()
    conn.close()
    return guests
