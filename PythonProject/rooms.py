from database import get_connection

def add_room(room_number: str, room_type: str, price: float, status: str,
             capacity: int, floor: int, description: str, image_url: str):
    """Add a new room to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO rooms (room_number, room_type, price, status, capacity, floor, description, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (room_number, room_type, price, status, capacity, floor, description, image_url))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding room: {e}")
        return False
    finally:
        conn.close()

def get_all_rooms():
    """Get all rooms."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM rooms ORDER BY room_number')
    rooms = cursor.fetchall()
    conn.close()
    return rooms

def get_available_rooms():
    """Get all available rooms."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rooms WHERE status = 'Available' ORDER BY room_number")
    rooms = cursor.fetchall()
    conn.close()
    return rooms

def get_room_by_id(room_id: int):
    """Get a room by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM rooms WHERE id = ?', (room_id,))
    room = cursor.fetchone()
    conn.close()
    return room

def update_room_status(room_id: int, status: str):
    """Update the status of a room."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE rooms SET status = ? WHERE id = ?', (status, room_id))
    conn.commit()
    conn.close()

def update_room(room_id: int, room_number: str, room_type: str, price: float,
                status: str, capacity: int, floor: int, description: str, image_url: str):
    """Update a room's details."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE rooms 
        SET room_number = ?, room_type = ?, price = ?, status = ?, 
            capacity = ?, floor = ?, description = ?, image_url = ?
        WHERE id = ?
    ''', (room_number, room_type, price, status, capacity, floor, description, image_url, room_id))
    conn.commit()
    conn.close()

def delete_room(room_id: int):
    """Delete a room."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM rooms WHERE id = ?', (room_id,))
    conn.commit()
    conn.close()
