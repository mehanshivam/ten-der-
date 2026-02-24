import sqlite3
import os
import sys

# Add root folder to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.models import conn

def save_tender(tender_data):
    """
    Inserts or updates a tender in the SQLite database.
    Expects a dictionary with keys matching the tenders table.
    """
    db = conn()
    cursor = db.cursor()
    
    # We use REPLACE INTO to handle duplicates cleanly based on the UNIQUE tender_id
    query = """
    REPLACE INTO tenders 
    (tender_id, title, department, state, city, value, publish_date, deadline_date, raw_text) 
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    # Extract values safely, defaulting to empty string or 0 if missing
    values = (
        tender_data.get("tender_id", ""),
        tender_data.get("title", ""),
        tender_data.get("department", ""),
        tender_data.get("state", ""),
        tender_data.get("city", ""),
        tender_data.get("value", 0),
        tender_data.get("publish_date", ""),
        tender_data.get("deadline_date", ""),
        tender_data.get("raw_text", "")
    )
    
    try:
        cursor.execute(query, values)
        db.commit()
    except Exception as e:
        print(f"[!] DB Insert Error for tender {tender_data.get('tender_id')}: {e}")
    finally:
        db.close()

def get_all_tenders():
    """Retrieve all tenders from the DB."""
    db = conn()
    db.row_factory = sqlite3.Row  # Returns rows as dictionaries
    cursor = db.cursor()
    cursor.execute("SELECT * FROM tenders ORDER BY id DESC")
    rows = cursor.fetchall()
    db.close()
    return [dict(row) for row in rows]
