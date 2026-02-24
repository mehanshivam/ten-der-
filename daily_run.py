import os
import sys

from db.models import create_tables
from db.storage import save_tender
from config import COMPANY_PROFILE
from processor.scorer import score_tender
from notifier.telegram import notify_tenders
from ingestion.pipeline import route_and_parse_file
import pandas as pd
import os
import sys
import argparse
import subprocess

def run_daily_pipeline(run_scraper=False):
    print("🚀 Starting Daily Tender Pipeline...")
    
    if run_scraper:
        print("\n[!] LIVE SCRAPE REQUESTED. Launching Tender247 Automation...")
        try:
             # 1. Download
             print("   -> 1/3 Running download_morning_tenders.py...")
             subprocess.run(["venv/bin/python", "Tender247_Scraper/download_morning_tenders.py"], check=True)
             
             # 2. Unpack
             print("   -> 2/3 Unpacking nested ZIPs (organize_tenders.py)...")
             subprocess.run(["venv/bin/python", "Tender247_Scraper/organize_tenders.py"], check=True)
             
             # 3. Parse Metadata HTML
             print("   -> 3/3 Generating parsed_tenders.csv metadata...")
             subprocess.run(["venv/bin/python", "Tender247_Scraper/parse_html.py"], check=True)
             print("[+] Live Scrape complete. Proceeding with Local Pipeline ingestion.")
        except subprocess.CalledProcessError as e:
             print(f"❌ Scraper failed. Exiting Pipeline. {e}")
             return

    # 1. Initialize DB (just in case)
    create_tables()
    
    csv_path = os.path.join(os.path.dirname(__file__), "Tender247_Scraper", "parsed_tenders.csv")
    if not os.path.exists(csv_path):
        print(f"❌ Could not find parsed tenders at {csv_path}")
        return

    print(f"\n[*] Step 1: Loading scraped tenders from {csv_path}...")
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return
        
    print(f"    -> Found {len(df)} tenders.")
    
    print("\n[*] Step 2: Extracting & Storing...")
    for index, row in df.iterrows():
        tender_id = str(row.get('Tender ID', '')) or str(row.get('TENDER NO.', ''))
        if not tender_id or pd.isna(tender_id):
             continue
             
        print(f"    -> Processing [{index + 1}/{len(df)}] {tender_id}")

        file_path = str(row.get('file_path', ''))
        raw_text = ""
        # 2a. EXTRACT RAW TEXT FROM DOWNLOADED FILES
        if file_path and not pd.isna(file_path):
            full_path = os.path.join(os.path.dirname(__file__), file_path)
            if os.path.exists(full_path):
                raw_text = route_and_parse_file(full_path)
            else:
                 print(f"       [!] File not found: {full_path}")
        
        # Determine value (combining CPPP and SPPP columns)
        value_str = str(row.get('Tender Value in ₹', '0'))
        if value_str == 'nan' or value_str == 'NA':
            value_str = str(row.get('Estimated Value', '0'))
        
        try:
             # handle commas and decimals
             clean_val = value_str.replace(',', '').replace(' INR', '')
             value = int(float(clean_val))
        except ValueError:
             value = 0

        # Structured Data mapping
        tender_data = {
            "tender_id": tender_id,
            "title": str(row.get('Title', '')) if not pd.isna(row.get('Title')) else str(row.get('Bid Title', '')),
            "department": str(row.get('Organisation Chain', '')) if not pd.isna(row.get('Organisation Chain')) else str(row.get('Organization Name', '')),
            "state": "Unknown", # We can refine this later or extract from HTML
            "city": str(row.get('Location', '')) if not pd.isna(row.get('Location')) else "Unknown",
            "value": value,
            "publish_date": str(row.get('Published Date', '')) if not pd.isna(row.get('Published Date')) else str(row.get('Bid Publish Date', '')),
            "deadline_date": str(row.get('Bid Submission End Date', '')) if not pd.isna(row.get('Bid Submission End Date')) else str(row.get('Bid Due Date', '')),
            "raw_text": raw_text
        }
        
        # Save to DB
        save_tender(tender_data)
        
        # 3. Score Tender
        actual_score = score_tender(tender_data)
        print(f"       Status: DB Saved | Score: {actual_score}")
        
        # 4. Notify if Score is high
        THRESHOLD = 30
        if actual_score >= THRESHOLD:
            print(f"       Action: Notifying Telegram... (Score {actual_score} >= {THRESHOLD})")
            notify_tenders(tender_data, actual_score)
            
    print("\n✅ Daily Pipeline Complete!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the daily Tender Pipeline.")
    parser.add_argument("--scrape", action="store_true", help="Run the live Playwright Scraper first")
    args = parser.parse_args()
    
    run_daily_pipeline(run_scraper=args.scrape)
