import requests
from bs4 import BeautifulSoup
import csv
import time
from datetime import datetime
import os

# Configuration
BASE_URL = "https://eprocure.gov.in/cppp/latestactivetendersnew"
CSV_FILE = f"cppp_tenders_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

# Headers (Minimal set that worked previously)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Upgrade-Insecure-Requests": "1"
}

def clean_text(text):
    """Clean extra whitespace and newlines."""
    if not text:
        return ""
    return " ".join(text.split())

def scrape_cppp():
    print(f"[*] Connecting to {BASE_URL}...")
    
    try:
        # Increased timeout to 60s
        response = requests.get(BASE_URL, headers=HEADERS, timeout=60)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the main data table
        # We look for the table that has the specific headers or is the largest
        tables = soup.find_all('table')
        target_table = None
        for table in tables:
            headers = [th.get_text(strip=True).lower() for th in table.find_all('th')]
            if any("title" in h for h in headers) or any("closing date" in h for h in headers):
                target_table = table
                break
        
        if not target_table:
            # Fallback for the simplified page structure
            # Sometimes headers are in the first tr, not th
            for table in tables:
                if len(table.find_all('tr')) > 5:
                    target_table = table
                    break

        if not target_table:
            print("[!] Could not find the tenders table.")
            return

        rows = target_table.find_all('tr')
        print(f"[*] Found {len(rows)} rows in table.")

        tenders = []
        
        # Skip header row (checking valid data rows)
        for row in rows[1:]:
            cells = row.find_all('td')
            if len(cells) < 5:
                continue
                
            # Column Mapping based on observed structure:
            # 0: Sl.No
            # 1: e-Published Date
            # 2: Bid Submission Closing Date
            # 3: Tender Opening Date
            # 4: Title / Ref.No. / Tender Id (Merged)
            # 5: Organisation Name
            
            published_date = clean_text(cells[1].get_text())
            closing_date = clean_text(cells[2].get_text())
            opening_date = clean_text(cells[3].get_text())
            
            # The Merged Column (Title / Ref / ID)
            # We use separator='|' to split the <br> tags if they exist
            merged_info_cell = cells[4]
            merged_text = merged_info_cell.get_text(separator='|', strip=True)
            parts = merged_text.split('|')
            
            # Heuristic to separate Title, Ref, and ID
            # Usually: Title | Ref No | Tender ID
            tender_title = parts[0] if len(parts) > 0 else ""
            ref_no = parts[1] if len(parts) > 1 else ""
            tender_id = parts[2] if len(parts) > 2 else ""
            
            # Sometimes there are only 2 parts, or order varies. 
            # Tender247 uses "Org Tender ID" as the unique key. 
            # In CPPP, the 'Tender ID' is usually the last numeric-like part (e.g., 2024_CPWD_...)
            
            org_name = clean_text(cells[5].get_text())
            
            
            # Extract Link and ID
            # Use 'merged_info_cell' where 'anchors' extraction should be
            anchors = merged_info_cell.find_all('a')
            source_link = anchors[0].get('href', '') if anchors else ""
            if source_link and not source_link.startswith('http'):
                source_link = f"https://eprocure.gov.in{source_link}"
            
            # IMPROVEMENT: Construct a stable Permlink
            # The URL is usually .../tendersfullview/BASE64_ID=...
            # We want to extract just the BASE64_ID, decode it to numeric, and use the clean URL.
            clean_link = source_link
            try:
                if 'tendersfullview' in source_link:
                    # Extract the part after tendersfullview/
                    enc_part = source_link.split('tendersfullview/')[-1]
                    # The ID is usually the first base64 chunk ending with = or before 'A13' junk
                    # Let's try to split by '=' and take the first part + '='
                    # But the junk often starts immediately.
                    # Looking at `MTM1NTAyOTQ=A13...`, splitting by '=' gives `MTM1NTAyOTQ` as first element.
                    base64_id_cand = enc_part.split('=')[0] + '='
                    
                    import base64
                    # Decode to get numeric ID
                    decoded_id = base64.b64decode(base64_id_cand).decode('utf-8')
                    if decoded_id.isdigit():
                         clean_link = f"https://eprocure.gov.in/eprocure/app?page=FrontEndTenderDetails&service=page&tnid={decoded_id}"
            except Exception as e:
                # Fallback to original if decoding fails
                print(f"Error decoding link {source_link}: {e}")
                pass

            tenders.append({
                "Tender Title": tender_title,
                "Reference No": ref_no,
                "Tender ID": tender_id,
                "Organisation": org_name,
                "Closing Date": closing_date,
                "Opening Date": opening_date,
                "Published Date": published_date,
                "Link": clean_link
            })

            print(f"    -> Scraped: {tender_id[:15]}... | {org_name[:30]}...")

        # Save to CSV
        if tenders:
            keys = tenders[0].keys()
            with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(tenders)
            print(f"\n[+] Successfully saved {len(tenders)} tenders to {CSV_FILE}")
        else:
            print("\n[!] No tenders extracted.")

    except Exception as e:
        print(f"[!] Error: {e}")

if __name__ == "__main__":
    scrape_cppp()
