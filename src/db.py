import sqlite3
import os
import hashlib
import pandas as pd
from datetime import datetime

DB_PATH = "data/app_database.db"

def get_connection():
    """Get SQLite database connection with dictionary-like row access."""
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password, salt=None):
    """Hash password securely using PBKDF2 HMAC SHA-256 with salt."""
    if salt is None:
        salt = os.urandom(16).hex()
    hashed = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    ).hex()
    return hashed, salt

def verify_password(password, stored_hash, salt):
    """Verify input password against stored hash and salt."""
    hashed, _ = hash_password(password, salt)
    return hashed == stored_hash

def init_db():
    """Initialize database tables and seed default admin/demo user and movies."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        salt TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'user',
        status TEXT NOT NULL DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create Movies Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS movies (
        show_id TEXT PRIMARY KEY,
        type TEXT,
        title TEXT,
        director TEXT,
        cast TEXT,
        country TEXT,
        date_added TEXT,
        release_year INTEGER,
        rating TEXT,
        duration TEXT,
        listed_in TEXT,
        description TEXT,
        imdb_score REAL
    )
    """)
    
    conn.commit()
    
    # Seed / Update Admin & Demo User
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        admin_hash, admin_salt = hash_password("AdminPassword123!")
        cursor.execute("""
        INSERT INTO users (username, email, password_hash, salt, full_name, role, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, ("admin", "admin@gmail.com", admin_hash, admin_salt, "System Administrator", "admin", "active"))
        
        user_hash, user_salt = hash_password("UserPassword123!")
        cursor.execute("""
        INSERT INTO users (username, email, password_hash, salt, full_name, role, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, ("demouser", "user@netflix.com", user_hash, user_salt, "Demo User", "user", "active"))
        
        conn.commit()
    else:
        # Ensure admin email is updated to admin@gmail.com
        cursor.execute("UPDATE users SET email = 'admin@gmail.com' WHERE username = 'admin' OR role = 'admin'")
        
        # Ensure demo user exists
        cursor.execute("SELECT * FROM users WHERE username = 'demouser'")
        if not cursor.fetchone():
            user_hash, user_salt = hash_password("UserPassword123!")
            cursor.execute("""
            INSERT INTO users (username, email, password_hash, salt, full_name, role, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, ("demouser", "user@netflix.com", user_hash, user_salt, "Demo User", "user", "active"))
            
        conn.commit()


        
    # Seed Movies from CSV if movies table is empty
    cursor.execute("SELECT COUNT(*) FROM movies")
    if cursor.fetchone()[0] == 0:
        csv_path = "data/netflix_titles.csv"
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            for _, row in df.iterrows():
                cursor.execute("""
                INSERT OR IGNORE INTO movies 
                (show_id, type, title, director, cast, country, date_added, release_year, rating, duration, listed_in, description, imdb_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(row.get('show_id', '')),
                    str(row.get('type', '')),
                    str(row.get('title', '')),
                    str(row.get('director', '')),
                    str(row.get('cast', '')),
                    str(row.get('country', '')),
                    str(row.get('date_added', '')),
                    int(row.get('release_year', 2024)) if pd.notna(row.get('release_year')) else 2024,
                    str(row.get('rating', 'TV-MA')),
                    str(row.get('duration', '')),
                    str(row.get('listed_in', '')),
                    str(row.get('description', '')),
                    float(row.get('imdb_score', 7.0)) if pd.notna(row.get('imdb_score')) else 7.0
                ))
            conn.commit()
            
    conn.close()

# User CRUD Functions
def get_user_by_identifier(identifier):
    """Find user by username or email."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? OR email = ?", (identifier.strip(), identifier.strip()))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def get_all_users():
    """Fetch all registered users."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, full_name, role, status, created_at FROM users ORDER BY created_at DESC")
    users = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return users

def create_user_account(username, email, password, full_name, role="user"):
    """Register a new user account with hashed password."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check duplicate username/email
    cursor.execute("SELECT * FROM users WHERE username = ? OR email = ?", (username.strip(), email.strip()))
    if cursor.fetchone():
        conn.close()
        return False, "Username or Email already registered!"
        
    pwd_hash, salt = hash_password(password)
    try:
        cursor.execute("""
        INSERT INTO users (username, email, password_hash, salt, full_name, role, status)
        VALUES (?, ?, ?, ?, ?, ?, 'active')
        """, (username.strip(), email.strip(), pwd_hash, salt, full_name.strip(), role))
        conn.commit()
        conn.close()
        return True, "Account created successfully!"
    except Exception as e:
        conn.close()
        return False, f"Database Error: {str(e)}"

def update_user_account(user_id, full_name, email, role, status):
    """Update user information (Admin tool)."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        UPDATE users 
        SET full_name = ?, email = ?, role = ?, status = ?
        WHERE id = ?
        """, (full_name.strip(), email.strip(), role, status, user_id))
        conn.commit()
        conn.close()
        return True, "User updated successfully!"
    except Exception as e:
        conn.close()
        return False, f"Error updating user: {str(e)}"

def delete_user_account(user_id):
    """Delete user account (Admin tool)."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        return True, "User deleted successfully!"
    except Exception as e:
        conn.close()
        return False, f"Error deleting user: {str(e)}"

# Movie CRUD Functions
def get_movies_dataframe():
    """Fetch movies dataset as a cleaned Pandas DataFrame."""
    from src.data_processor import clean_data
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM movies", conn)
    conn.close()
    if not df.empty:
        return clean_data(df)
    return df


def add_movie_record(movie_dict):
    """Add a new movie to database and sync to CSV."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Generate unique show_id if missing
    show_id = movie_dict.get('show_id')
    if not show_id:
        cursor.execute("SELECT COUNT(*) FROM movies")
        count = cursor.fetchone()[0] + 1
        show_id = f"s{count}"
        
    try:
        cursor.execute("""
        INSERT INTO movies (show_id, type, title, director, cast, country, date_added, release_year, rating, duration, listed_in, description, imdb_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            show_id,
            movie_dict.get('type', 'Movie'),
            movie_dict.get('title', 'Untitled'),
            movie_dict.get('director', 'Unknown Director'),
            movie_dict.get('cast', 'Unknown Cast'),
            movie_dict.get('country', 'United States'),
            movie_dict.get('date_added', datetime.now().strftime("%B %d, %Y")),
            int(movie_dict.get('release_year', 2024)),
            movie_dict.get('rating', 'PG-13'),
            movie_dict.get('duration', '100 min'),
            movie_dict.get('listed_in', 'Dramas'),
            movie_dict.get('description', ''),
            float(movie_dict.get('imdb_score', 7.0))
        ))
        conn.commit()
        conn.close()
        sync_db_to_csv()
        return True, f"Movie '{movie_dict.get('title')}' added successfully!"
    except Exception as e:
        conn.close()
        return False, f"Error adding movie: {str(e)}"

def update_movie_record(show_id, movie_dict):
    """Update movie details in DB and CSV."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        UPDATE movies
        SET type=?, title=?, director=?, cast=?, country=?, date_added=?, release_year=?, rating=?, duration=?, listed_in=?, description=?, imdb_score=?
        WHERE show_id=?
        """, (
            movie_dict.get('type'),
            movie_dict.get('title'),
            movie_dict.get('director'),
            movie_dict.get('cast'),
            movie_dict.get('country'),
            movie_dict.get('date_added'),
            int(movie_dict.get('release_year')),
            movie_dict.get('rating'),
            movie_dict.get('duration'),
            movie_dict.get('listed_in'),
            movie_dict.get('description'),
            float(movie_dict.get('imdb_score')),
            show_id
        ))
        conn.commit()
        conn.close()
        sync_db_to_csv()
        return True, f"Movie '{movie_dict.get('title')}' updated successfully!"
    except Exception as e:
        conn.close()
        return False, f"Error updating movie: {str(e)}"

def delete_movie_record(show_id):
    """Delete movie from database and CSV."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM movies WHERE show_id=?", (show_id,))
        conn.commit()
        conn.close()
        sync_db_to_csv()
        return True, "Movie deleted successfully!"
    except Exception as e:
        conn.close()
        return False, f"Error deleting movie: {str(e)}"

def sync_db_to_csv():
    """Sync SQLite movies table back to data/netflix_titles.csv."""
    df = get_movies_dataframe()
    df.to_csv("data/netflix_titles.csv", index=False)
