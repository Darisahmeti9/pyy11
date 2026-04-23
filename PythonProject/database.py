import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'reservations.db')

def get_connection():
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    """Create all necessary tables for the reservation system."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create admins table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create rooms table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT UNIQUE NOT NULL,
            room_type TEXT NOT NULL,
            price REAL NOT NULL,
            status TEXT DEFAULT 'Available',
            capacity INTEGER DEFAULT 2,
            floor INTEGER DEFAULT 1,
            description TEXT,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create guests table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS guests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            passport TEXT,
            address TEXT,
            nationality TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create bookings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guest_id INTEGER NOT NULL,
            room_id INTEGER NOT NULL,
            check_in DATE NOT NULL,
            check_out DATE NOT NULL,
            guests_count INTEGER DEFAULT 1,
            special_request TEXT,
            payment_method TEXT,
            status TEXT DEFAULT 'Confirmed',
            total_amount REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (guest_id) REFERENCES guests(id),
            FOREIGN KEY (room_id) REFERENCES rooms(id)
        )
    ''')
    
    # Create invoices table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'Pending',
            issued_date DATE DEFAULT CURRENT_DATE,
            paid_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (booking_id) REFERENCES bookings(id)
        )
    ''')
    
    # Insert default admin if not exists
    cursor.execute('''
        INSERT OR IGNORE INTO admins (username, password)
        VALUES ('admin', 'admin123')
    ''')
    
    # Insert sample rooms if none exist
    cursor.execute('SELECT COUNT(*) FROM rooms')
    if cursor.fetchone()[0] == 0:
        sample_rooms = [
            ('101', 'Standard', 99.99, 'Available', 2, 1, 'Cozy standard room with city view', ''),
            ('102', 'Standard', 99.99, 'Available', 2, 1, 'Standard room with garden view', ''),
            ('201', 'Deluxe', 149.99, 'Available', 3, 2, 'Spacious deluxe room with balcony', ''),
            ('202', 'Deluxe', 149.99, 'Available', 3, 2, 'Deluxe room with ocean view', ''),
            ('301', 'Suite', 249.99, 'Available', 4, 3, 'Luxury suite with living area', ''),
            ('302', 'Presidential', 499.99, 'Available', 6, 3, 'Premium presidential suite', ''),
        ]
        cursor.executemany('''
            INSERT INTO rooms (room_number, room_type, price, status, capacity, floor, description, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_rooms)
    
    conn.commit()
    conn.close()

def get_db_connection():
    """Alias for get_connection for backward compatibility."""
    return get_connection()

def init_db():
    """Initialize the database by creating tables."""
    create_tables()
