from database import get_connection

def login_admin(username: str, password: str):
    """Authenticate admin user."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT * FROM admins WHERE username = ? AND password = ?',
        (username, password)
    )
    admin = cursor.fetchone()
    conn.close()
    return admin

def create_admin(username: str, password: str):
    """Create a new admin user."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO admins (username, password) VALUES (?, ?)',
            (username, password)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error creating admin: {e}")
        return False
    finally:
        conn.close()

def get_all_admins():
    """Get all admin users."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, created_at FROM admins')
    admins = cursor.fetchall()
    conn.close()
    return admins
