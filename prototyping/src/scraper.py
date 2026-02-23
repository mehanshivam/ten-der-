import requests
from bs4 import BeautifulSoup
import pandas as pd
import threading
import os
import sys

# Ensure we can find the data directory relative to this script
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

CSV_PATH = os.path.join(DATA_DIR, 'tenders.csv')

def fetch_tenders():
    url = "https://eprocure.gov.in/cppp/latestactivetendersnew"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Upgrade-Insecure-Requests": "1"
    }

    print(f"Fetching {url}...")
    try:
        # Suppress insecure request warning
        requests.packages.urllib3.disable_warnings(requests.packages.urllib3.exceptions.InsecureRequestWarning)
        response = requests.get(url, headers=headers, timeout=30, verify=False)
        if response.status_code != 200:
            print(f"Failed to fetch page. Status: {response.status_code}")
            return False

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the main table (heuristic: max rows)
        tables = soup.find_all('table')
        if not tables:
            print("No tables found.")
            return False
            
        main_table = max(tables, key=lambda t: len(t.find_all('tr')))
        rows = main_table.find_all('tr')
        
        tenders = []
        # Skip header row (0)
        for row in rows[1:]:
            cells = row.find_all('td')
            if len(cells) < 5: # Expecting at least 5 cols usually
                continue
                
            # These indices are guesses based on generic CPPP layout, usually:
            # 0: S.No, 1: e-Published Date, 2: Closing Date, 3: Opening Date, 4: Title/Ref No, 5: Organisation Chain, 6: Tender ID (maybe?)
            # Let's try to extract text and Detail Link
            
            # Use 'a' tag for detail link
            link_tag = row.find('a')
            detail_url = ""
            if link_tag and link_tag.get('href'):
                href = link_tag.get('href')
                if href.startswith('http'):
                    detail_url = href
                else: # Generic relative path handling if needed, usually CPPP is absolute or JS
                    detail_url = href # Placeholder

            # Extracting text from cells - this mapping might need adjustment based on actual table columns
            # Assuming typical layout: [Date, Closing Date, Opening Date, Title/Work, Org, TenderID] or similar
            # Since we don't have exact column map from test_cppp.py, we'll store generic fields
            
            # Let's just grab the text for now
            row_data = [c.get_text(strip=True) for c in cells]
            
            # Heuristic for Tender ID: usually roughly 202X_...
            tender_id = "Unknown"
            title = "Untitled"
            
            # Try to identify Tender ID (often in the last few columns)
            for text in row_data:
                if '202' in text and '_' in text:
                    tender_id = text
                    break
            
            # Try to identify Title (usually longest text)
            title = max(row_data, key=len)
            
            # Closing date: look for date pattern dd-Mon-YYYY
            closing_date = ""
            for text in row_data:
                if '-' in text and len(text) < 20 and any(char.isdigit() for char in text):
                    closing_date = text
                    # heuristic: first date found might be publish, second closing. 
                    # For MVP let's store all text
                    
            tenders.append({
                'TenderID': tender_id,
                'Title': title,
                'ClosingDate': closing_date,
                'DetailUrl': detail_url,
                'Raw': " | ".join(row_data),
                'LocalPath': '' # Will be filled by downloader
            })

        print(f"Found {len(tenders)} tenders.")
        
        # Save to CSV
        df = pd.DataFrame(tenders)
        df.to_csv(CSV_PATH, index=False)
        print(f"Saved to {CSV_PATH}")
        return True

    except Exception as e:
        print(f"Error scraping: {e}")
        return False

if __name__ == "__main__":
    fetch_tenders()
