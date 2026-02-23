import os
import re
import pandas as pd
from bs4 import BeautifulSoup

DOWNLOADS_DIR = "Tender247_Scraper/downloads"
OUTPUT_FILE = "Tender247_Scraper/parsed_tenders.csv"
ISSUES_FILE = "Tender247_Scraper/parsing_issues.csv"

def identify_portal(soup, text_content):
    """
    Fingerprint the HTML to determine the portal format.
    Returns: 'CPPP', 'GeM', 'Rajasthan_SPPP', 'CHEPS', or 'Unknown'
    """
    # 1. CPPP (Central)
    if soup.find("td", class_="td_caption"):
        return "CPPP"
    
    # 2. Rajasthan SPPP
    if soup.find("table", class_="example3"):
        return "Rajasthan_SPPP"
    
    # 3. Chhattisgarh (CHEPS)
    if soup.find("td", class_="fieldLabel"):
        return "CHEPS"
        
    # 4. GeM (Government e-Marketplace) - Text based
    if "Bid Number: GEM/" in text_content or "GEM/" in text_content:
        return "GeM"
        
    return "Unknown"

def is_fragment(soup, text_content):
    """
    Detect if the file is likely just a fragment/link container.
    """
    # Heuristic 1: Very short content
    if len(text_content) < 500:
        return True
    
    # Heuristic 2: Contains 'redirect' or 'click here' style solitary links
    # (Checking the specific structure from the known fragments)
    if soup.find("td", onclick=re.compile(r"redirectLink")):
        return True
        
    return False

def parse_cppp(soup):
    data = {}
    rows = soup.find_all("tr")
    for row in rows:
        captions = row.find_all("td", class_="td_caption")
        fields = row.find_all("td", class_="td_field")
        
        if len(captions) == 1 and len(fields) == 1:
            data[captions[0].get_text(strip=True)] = fields[0].get_text(strip=True)
            
        elif len(captions) > 0 and len(fields) > 0:
            cells = row.find_all("td")
            for i in range(len(cells) - 1):
                if "td_caption" in cells[i].get("class", []) and "td_field" in cells[i+1].get("class", []):
                    data[cells[i].get_text(strip=True)] = cells[i+1].get_text(strip=True)
    return data

def parse_rajasthan(soup):
    data = {}
    tables = soup.find_all("table", class_="example3")
    for table in tables:
        t_rows = table.find_all("tr")
        for row in t_rows:
            cells = row.find_all(["td", "th"])
            if len(cells) >= 2:
                key = cells[0].get_text(strip=True).replace(":", "")
                val = cells[1].get_text(strip=True)
                if key and val:
                    data[key] = val
    return data

def parse_cheps(soup):
    data = {}
    rows = soup.find_all("tr")
    for row in rows:
        cells = row.find_all("td")
        for i in range(len(cells) - 1):
            if "fieldLabel" in cells[i].get("class", []) and "field" in cells[i+1].get("class", []):
                data[cells[i].get_text(strip=True)] = cells[i+1].get_text(strip=True)
    return data

def parse_gem(text_content):
    data = {}
    # Enhanced patterns to handle newlines, colons, and spacing variations
    gem_patterns = {
        "Tender Reference Number": r"Bid Number\s*[:\-\n]+\s*(GEM/\d+/B/\d+)",
        "Bid End Date": r"(?:Bid End Date/Time|Bid End Date)\s*[:\-\n]+\s*(\d{2}-\d{2}-\d{4}\s\d{2}:\d{2}:\d{2})",
        "Bid Opening Date": r"(?:Bid Opening Date/Time|Bid Opening Date)\s*[:\-\n]+\s*(\d{2}-\d{2}-\d{4}\s\d{2}:\d{2}:\d{2})",
        "Organisation Name": r"Organisation Name\s*[:\-\n]+\s*(.*?)(?:\n|$)",
        "Department Name": r"Department Name\s*[:\-\n]+\s*(.*?)(?:\n|$)",
        "Estimated Bid Value": r"Estimated Bid Value\s*[:\-\n]+\s*(\d+)",
        "EMD Amount": r"EMD Amount\s*[:\-\n]+\s*(\d+)"
    }
    
    for key, pattern in gem_patterns.items():
        # Use re.DOTALL is risky if .* is greedy, so we stick to restricted matching for values or precise lookups
        # Actually, for the multiline structure "Key\nValue", \s* includes newlines.
        match = re.search(pattern, text_content, re.IGNORECASE | re.MULTILINE)
        if match:
            val = match.group(1).strip()
            # Clean up potential trail characters if the regex grabbed too much
            val = val.split('\n')[0].strip()
            data[key] = val
            
    # Priority Fix: If Organisation Name exists, do not use Department Name for the main org chain
    # because Department Name in GeM is often generic (e.g. "Banking Sector")
    if "Organisation Name" in data and "Department Name" in data:
        del data["Department Name"]

    if "Organisation Name" in data:
         data["Title"] = f"GeM Bid: {data.get('Organisation Name')} - {data.get('Tender Reference Number', 'Unknown')}"
    return data


def normalize_data(data):
    key_map = {
        "NIB Reference no": "Tender Reference Number",
        "UBN": "Tender ID",
        "Bid Amount": "Estimated Bid Value",
        "Bid End Date/Time": "Bid Submission End Date",
        "Bid Opening Date/Time": "Bid Opening Date",
        "Bid End Date": "Bid Submission End Date", # GEM Fix
        "Bid Opening Date": "Bid Opening Date", # GEM Fix
        "Bid Number": "Tender Reference Number",
        "Organisation Name": "Organisation Chain",
        "Department Name": "Organisation Chain",
        "Procuring Entity Name": "Organisation Chain", # Fallback if Dept Name missing (Rajasthan)
        "EMD Amount in ₹": "EMD Amount",
        "Earnest Money Deposit (EMD)": "EMD Amount"
    }
    
    clean_data = {}
    for k, v in data.items():
        clean_key = re.sub(r'\s+', ' ', k).strip().replace(":", "") 
        if clean_key in key_map:
            clean_key = key_map[clean_key]
        
        # Clean value: remove non-breaking spaces, excessive whitespace
        clean_val = re.sub(r'\s+', ' ', v).strip()
        
        if clean_key:
             clean_data[clean_key] = clean_val
             
    return clean_data

def process_html_files():
    all_tenders = []
    issues = []
    
    for root, dirs, files in os.walk(DOWNLOADS_DIR):
        for file in files:
            if file.lower().endswith(".html"):
                file_path = os.path.join(root, file)
                print(f"Processing: {file_path}")
                
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                        soup = BeautifulSoup(content, "html.parser")
                        text_content = soup.get_text(separator="\n")
                        
                    # 1. Fragment Detection
                    if is_fragment(soup, text_content):
                        print(f"  -> Detected as FRAGMENT. Skipping.")
                        issues.append({"file": file_path, "reason": "HTML Fragment / Redirect Link"})
                        continue
                        
                    # 2. Portal Fingerprinting
                    portal = identify_portal(soup, text_content)
                    print(f"  -> Identified Portal: {portal}")
                    
                    # 3. Targeted Parsing
                    data = {}
                    if portal == "CPPP":
                        data = parse_cppp(soup)
                    elif portal == "Rajasthan_SPPP":
                        data = parse_rajasthan(soup)
                    elif portal == "CHEPS":
                        data = parse_cheps(soup)
                    elif portal == "GeM":
                        data = parse_gem(text_content)
                    else:
                        print(f"  -> ❌ Unknown Portal format.")
                        issues.append({"file": file_path, "reason": "Unknown Portal Format"})
                        # Try fallback generic regex? Or just fail? 
                        # User wants reports, so let's fail and report.
                        continue

                    if data:
                        clean_data = normalize_data(data)
                        clean_data["file_path"] = file_path
                        clean_data["Parser Strategy"] = portal
                        all_tenders.append(clean_data)
                    else:
                        issues.append({"file": file_path, "reason": "Parsed but no data found"})

                except Exception as e:
                    print(f"Error reading {file_path}: {e}")
                    issues.append({"file": file_path, "reason": f"Exception: {str(e)}"})

    # Save Successful Tenders
    if all_tenders:
        df = pd.DataFrame(all_tenders)
        # Ensure common columns exist
        common_cols = ["Tender ID", "Tender Reference Number", "Organisation Chain", "Tender Fee", "EMD Amount", "Bid Submission End Date", "Bid Opening Date"]
        for col in common_cols:
            if col not in df.columns:
                df[col] = None
                
        # Reorder
        cols = ["Tender Reference Number", "Tender ID", "Organisation Chain", "Parser Strategy"] + [c for c in df.columns if c not in ["Tender Reference Number", "Tender ID", "Organisation Chain", "Parser Strategy", "file_path"]] + ["file_path"]
        df = df[cols]
        
        df.to_csv(OUTPUT_FILE, index=False)
        print(f"\n✅ Saved successfully parsed data to {OUTPUT_FILE} ({len(df)} records)")
        print("\n--- Strategy Breakdown ---")
        print(df["Parser Strategy"].value_counts())

    # Save Issues
    if issues:
        pd.DataFrame(issues).to_csv(ISSUES_FILE, index=False)
        print(f"\n⚠️  Saved {len(issues)} issues to {ISSUES_FILE}")
        print("   (Check this file for 'Unknown' portals or 'Fragments')")

if __name__ == "__main__":
    process_html_files()
