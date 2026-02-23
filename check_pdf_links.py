
import os
from bs4 import BeautifulSoup
from urllib.parse import unquote

def check_pdf_links(file_paths):
    print(f"Checking {len(file_paths)} files for linked PDFs...")
    
    for html_path in file_paths:
        if not os.path.exists(html_path):
            print(f"File not found: {html_path}")
            continue
            
        print(f"\n--- Checking: {os.path.basename(html_path)} ---")
        try:
            with open(html_path, "r", encoding="utf-8") as f:
                soup = BeautifulSoup(f, "html.parser")
                
            # Find the first link (assuming it's the main download link as seen in samples)
            link = soup.find("a")
            if link and link.get("href"):
                href = link.get("href")
                # Extract filename from URL (e.g., /media/documents/Banquet_Party_quotation.pdf -> Banquet_Party_quotation.pdf)
                pdf_filename = os.path.basename(unquote(href))
                
                # Check directly in the same folder
                folder_path = os.path.dirname(html_path)
                expected_pdf_path = os.path.join(folder_path, pdf_filename)
                
                if os.path.exists(expected_pdf_path):
                    print(f"✅ FOUND: PDF '{pdf_filename}' exists in the folder.")
                else:
                    # Also check if *any* PDF exists in that folder, maybe name is different?
                    pdfs_in_folder = [f for f in os.listdir(folder_path) if f.lower().endswith(".pdf")]
                    if pdfs_in_folder:
                        print(f"⚠️  MISSING EXACT MATCH: '{pdf_filename}' not found.")
                        print(f"   BUT folder contains: {pdfs_in_folder}")
                    else:
                        print(f"❌ MISSING: '{pdf_filename}' not found and NO PDFs in folder.")
            else:
                print("ℹ️  No links found in this HTML fragment.")
                
        except Exception as e:
            print(f"Error processing {html_path}: {e}")

if __name__ == "__main__":
    files_to_check = [
        "Tender247_Scraper/downloads/2026-02-18/extracted/Tender_16_97587115/195249424.html",
        "Tender247_Scraper/downloads/2026-02-18/extracted/Tender_17_97602953/195277481.html",
        "Tender247_Scraper/downloads/2026-02-18/extracted/Tender_13_97588426/195252471.html"
    ]
    check_pdf_links(files_to_check)
