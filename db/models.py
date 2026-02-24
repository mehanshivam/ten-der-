import sqlite3
import os
import sys

# Add root folder to sys.path so we can import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH

def conn():
    """Create and return a database connection."""
    return sqlite3.connect(DB_PATH)

def create_tables():
    """Initialize the exact database schema requested."""
    db = conn()
    cursor = db.cursor()
    
    # 1. Tenders Table
    # Stores the core structured data extracted from portals
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tenders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tender_id TEXT UNIQUE,
        title TEXT,
        department TEXT,
        state TEXT,
        city TEXT,
        value INTEGER,
        publish_date TEXT,
        deadline_date TEXT,
        raw_text TEXT
    );""")
    
    # 2. Eligibility Table
    # Stores specific business requirements linked to a tender
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS eligibility (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tender_id TEXT,
        min_turnover INTEGER,
        certs TEXT,
        FOREIGN KEY (tender_id) REFERENCES tenders(tender_id)
    );""")
    
    db.commit()
    db.close()
    print(f"[+] Database initialized at: {DB_PATH}")

if __name__ == "__main__":
    # If this file is run directly, simply create the tables.
    create_tables()
