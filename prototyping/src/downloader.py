import pandas as pd
import requests
import os
import time

# Configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DOWNLOAD_DIR = os.path.join(BASE_DIR, 'downloads')
CSV_PATH = os.path.join(DATA_DIR, 'tenders.csv')

if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

def download_pdfs():
    if not os.path.exists(CSV_PATH):
        print("No tender data found. Run scraper.py first.")
        return

    df = pd.read_csv(CSV_PATH)
    
    # Check if LocalPath column exists, create if not
    if 'LocalPath' not in df.columns:
        df['LocalPath'] = ''
        
    for index, row in df.iterrows():
        tender_id = row.get('TenderID', f"tender_{index}")
        detail_url = row.get('DetailUrl')
        
        # Skip if no URL or already downloaded
        current_path = row.get('LocalPath')
        if not pd.isna(current_path) and current_path != '' and os.path.exists(current_path):
            print(f"Skipping {tender_id}, already downloaded.")
            continue
            
        if not detail_url or str(detail_url) == 'nan':
            print(f"Skipping {tender_id}, no URL.")
            continue
            
        print(f"Processing {tender_id}...")
        
        # Here we would visit the page and find the actual PDF link.
        # Since this is a prototype/MVP scaffold, we'll create a dummy PDF or 
        # just download the detail page itself as a placeholder if no direct PDF link logic is complex.
        # For the "Smart Proxy" concept, let's grab the HTML of the detail page as the "document" for now
        # until we reverse engineer the CPPP PDF download (which often requires Javascript/cookies).
        
        # Mocking the PDF download for the prototype to ensure workflow works
        # Real implementation needs BeautifulSoup on detail_url to find the .pdf href
        
        filename = f"{tender_id.replace('/', '_')}.pdf" # Clean filename
        save_path = os.path.join(DOWNLOAD_DIR, filename)
        
        try:
            # Generate a VALID PDF placeholder using fpdf2
            from fpdf import FPDF
            
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Helvetica", size=12)
            
            # Add a title
            pdf.set_font("Helvetica", style='B', size=16)
            pdf.multi_cell(0, 10, f"Tender Document Placeholder")
            pdf.ln(10)
            
            # Add details
            pdf.set_font("Helvetica", size=12)
            safe_id = tender_id.encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 10, f"Tender ID: {safe_id}")
            pdf.ln(5)
            
            safe_url = str(detail_url).encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 10, f"Source URL: {safe_url}")
            pdf.ln(20)
            
            pdf.set_text_color(100, 100, 100)
            pdf.multi_cell(0, 10, "(This is a generated placeholder. In production, the real PDF would be downloaded here.)")
            
            pdf.output(save_path)
            
            print(f"Downloaded valid placeholder to {save_path}")
            
            # Update dataframe
            df.at[index, 'LocalPath'] = save_path
            
            # Be nice to the server
            time.sleep(0.1)
            
        except Exception as e:
            print(f"Failed to download {tender_id}: {e}")
            
    # Save updated CSV
    df.to_csv(CSV_PATH, index=False)
    print("Download cycle complete.")

if __name__ == "__main__":
    download_pdfs()
