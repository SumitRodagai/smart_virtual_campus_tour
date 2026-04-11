import sqlite3
from flask import g
import os

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            'campus_navigator.db',
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db(app):
    with app.app_context():
        db = get_db()
        
        # Create tables
        db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                is_admin BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        db.execute('''
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                image_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        db.execute('''
            CREATE TABLE IF NOT EXISTS steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                from_location_id INTEGER,
                to_location_id INTEGER,
                image_path TEXT NOT NULL,
                description TEXT,
                step_order INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (from_location_id) REFERENCES locations (id),
                FOREIGN KEY (to_location_id) REFERENCES locations (id)
            )
        ''')
        
        db.execute('''
            CREATE TABLE IF NOT EXISTS explore_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id INTEGER,
                image_path TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations (id)
            )
        ''')
        
        db.execute('''
            CREATE TABLE IF NOT EXISTS connections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                from_location_id INTEGER,
                to_location_id INTEGER,
                distance INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (from_location_id) REFERENCES locations (id),
                FOREIGN KEY (to_location_id) REFERENCES locations (id),
                UNIQUE(from_location_id, to_location_id)
            )
        ''')
        
        db.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                tour_rating INTEGER NOT NULL,
                comments TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Create default admin user
        from werkzeug.security import generate_password_hash
        try:
            db.execute(
                'INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, ?)',
                ('admin', 'admin@gmail.com', generate_password_hash('admin123'), True)
            )
            print("✅ Default admin user created: admin@gmail.com / admin123")
        except sqlite3.IntegrityError:
            print("ℹ️  Admin user already exists")
        
        # Insert default locations
        default_locations = [
            ('College Gate', 'Main entrance with security checkpoint'),
            ('Admin Block', 'Administrative offices and principal office'),
            ('EC Block', 'Electronics and Communication department'),
            ('Girls Hostel', 'Residential accommodation for female students'),
            ('ISE Block And CSE Block', 'Information Science and Engineering & Computer Science department'),
            ('Architecture Block', 'Architecture department with design studios'),
            ('AIML Block', 'Artificial Intelligence and Machine Learning department'),
            ('Library', 'Central library with extensive resources'),
            ('Food Court', 'Campus dining area with multiple options'),
            ('Auditorium', 'Main event hall for seminars and events'),
            ('Temple', 'Campus spiritual center'),
            ('Placement Cell', 'Career development and placement office'),
            ('Mech Block', 'Mechanical Engineering department'),
            ('Basket Ball Court', 'Sports facility for basketball')
        ]
        
        for name, desc in default_locations:
            try:
                db.execute(
                    'INSERT INTO locations (name, description) VALUES (?, ?)',
                    (name, desc)
                )
            except sqlite3.IntegrityError:
                pass
        
        # Insert some sample connections
        sample_connections = [
            (1, 2, 1), (1, 13, 1), (1, 14, 1),
            (2, 1, 1), (2, 3, 1), (2, 5, 1),
            (3, 2, 1), (3, 4, 1), (3, 5, 1),
            (4, 3, 1),
            (5, 2, 1), (5, 3, 1), (5, 6, 1), (5, 8, 1),
            (6, 5, 1), (6, 7, 1), (6, 8, 1),
            (7, 6, 1),
            (8, 5, 1), (8, 6, 1), (8, 9, 1),
            (9, 8, 1), (9, 10, 1), (9, 11, 1), (9, 12, 1),
            (10, 9, 1), (10, 11, 1), (10, 12, 1),
            (11, 9, 1), (11, 10, 1), (11, 12, 1),
            (12, 9, 1), (12, 10, 1), (12, 11, 1), (12, 13, 1),
            (13, 1, 1), (13, 12, 1), (13, 14, 1),
            (14, 1, 1), (14, 13, 1)
        ]
        
        for from_id, to_id, dist in sample_connections:
            try:
                db.execute(
                    'INSERT OR IGNORE INTO connections (from_location_id, to_location_id, distance) VALUES (?, ?, ?)',
                    (from_id, to_id, dist)
                )
            except sqlite3.IntegrityError:
                pass
        
        db.commit()
        print("✅ Database initialized successfully!")

# These are placeholder classes for the import statements
class User:
    """User model placeholder"""
    pass

class Location:
    """Location model placeholder"""
    pass

class Step:
    """Step model placeholder"""
    pass

class ExploreImage:
    """ExploreImage model placeholder"""
    pass

class Feedback:
    """Feedback model placeholder"""
    pass

class Connection:
    """Connection model placeholder"""
    pass