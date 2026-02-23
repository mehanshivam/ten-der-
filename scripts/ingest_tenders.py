import os
import json
import uuid
import logging
from pathlib import Path
import PyPDF2
from bs4 import BeautifulSoup
import pandas as pd

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

SOURCE_DIR = "Tender247_Scraper/downloads/2026-02-18/extracted"
OUTPUT_FILE = "extracted_tenders.jsonl"

def extract_text_from_pdf(filepath):
    try:
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
    except Exception as e:
        logging.error(f"Error reading PDF {filepath}: {e}")
        return ""

def extract_text_from_html(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            soup = BeautifulSoup(f, 'html.parser')
            # Kill all script and style elements
            for script in soup(["script", "style"]):
                script.extract()
            text = soup.get_text(separator=' ')
            # Break into lines and remove leading and trailing space on each
            lines = (line.strip() for line in text.splitlines())
            # Break multi-headlines into a line each
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            return text
    except Exception as e:
        logging.error(f"Error reading HTML {filepath}: {e}")
        return ""

def extract_text_from_excel(filepath):
    try:
        df = pd.read_excel(filepath)
        return df.to_string()
    except Exception as e:
        logging.error(f"Error reading Excel {filepath}: {e}")
        return ""

def extract_text_from_txt(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        logging.error(f"Error reading TXT {filepath}: {e}")
        return ""

def process_directory(directory):
    records = []
    
    # Walk through all directories and files
    for root, dirs, files in os.walk(directory):
        for filename in files:
            filepath = os.path.join(root, filename)
            # path relative to the extraction root
            rel_path = os.path.relpath(filepath, directory)
            
            ext = os.path.splitext(filename)[1].lower()
            text = ""
            
            if ext == '.pdf':
                text = extract_text_from_pdf(filepath)
            elif ext in ['.html', '.htm']:
                text = extract_text_from_html(filepath)
            elif ext in ['.xlsx', '.xls']:
                text = extract_text_from_excel(filepath)
            elif ext == '.txt':
                text = extract_text_from_txt(filepath)
            else:
                continue # Skip unsupported files
            
            if not text or len(text.strip()) < 10:
                logging.warning(f"Skipping empty or too short file: {filepath}")
                continue

            # Create a record
            # We use a UUID or hash for ID to avoid issues with special chars in filenames
            # But creating a deterministic ID based on path is good for updates
            doc_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, rel_path))
            
            record = {
                "id": doc_id,
                "text": text,
                "metadata": {
                    "filename": filename,
                    "path": rel_path,
                    "type": ext[1:] if ext.startswith('.') else ext,
                    "source": "tender_scraper_2026-02-18"
                }
            }
            records.append(record)
            logging.info(f"Processed {filename} -> {len(text)} chars")

    return records

def main():
    logging.info(f"Starting extraction from {SOURCE_DIR}")
    if not os.path.exists(SOURCE_DIR):
        logging.error(f"Directory not found: {SOURCE_DIR}")
        return

    records = process_directory(SOURCE_DIR)
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for record in records:
            f.write(json.dumps(record) + '\n')
            
    logging.info(f"Extraction complete. {len(records)} records saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
