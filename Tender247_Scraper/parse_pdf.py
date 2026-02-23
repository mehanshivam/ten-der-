import re
import sys
from pypdf import PdfReader

def extract_text_from_pdf(pdf_path):
    """
    Extracts all text from a PDF file.
    """
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
        return ""

def parse_pdf_content(text_content):
    """
    Parses key metadata from PDF text content using Regex.
    """
    data = {}
    
    # regex patterns (Flexible to catch common variations)
    patterns = {
        "Tender Reference Number": [
            r"Tender Ref\.?\s*No\.?\s*[:\-\s]+([A-Za-z0-9/\-]+)",
            r"Bid Number\s*[:\-\s]+(GEM/[A-Z0-9/]+)",
            r"Ref\.?\s*No\.?\s*[:\-\s]+([A-Za-z0-9/\-]+)"
        ],
        "Tender ID": [
            r"Tender ID\s*[:\-\s]+([0-9_]+)",
            r"UBN\s*[:\-\s]+([A-Za-z0-9]+)"
        ],
        "Bid Submission End Date": [
            r"(?:Bid Submission End Date|Bid End Date)\s*[:\-\s]+(\d{2}[-/]\d{2}[-/]\d{4}\s+\d{2}:\d{2}(?::\d{2})?(?:\s?[AP]M)?)",
            r"Last Date.*?Submission\s*[:\-\s]+(\d{2}[-/]\d{2}[-/]\d{4})"
        ],
        "Bid Opening Date": [
            r"(?:Bid Opening Date|Opening Date)\s*[:\-\s]+(\d{2}[-/]\d{2}[-/]\d{4}\s+\d{2}:\d{2}(?::\d{2})?(?:\s?[AP]M)?)",
        ],
        "EMD Amount": [
             r"EMD Amount\s*[:\-\s]+(?:Rs\.?|₹)?\s*([\d,]+\.?\d*)",
             r"Earnest Money\s*[:\-\s]+(?:Rs\.?|₹)?\s*([\d,]+\.?\d*)",
             r"EMD\s*[:\-\s]+(?:Rs\.?|₹)?\s*([\d,]+\.?\d*)"
        ],
        "Tender Fee": [
            r"Tender Fee\s*[:\-\s]+(?:Rs\.?|₹)?\s*([\d,]+\.?\d*)",
             r"Cost of Tender\s*[:\-\s]+(?:Rs\.?|₹)?\s*([\d,]+\.?\d*)"
        ],
        "Organisation Chain": [
            r"Organisation Chain\s*[:\-\s]+(.*?)(?:\n|$)",
            r"Department Name\s*[:\-\s]+(.*?)(?:\n|$)",
            r"Name of Work\s*[:\-\s]+.*?(?:\n|$)(\w[\w\s,\.]+)" # Sometimes Org is near Name of Work? Risky.
        ]
    }

    for key, pattern_list in patterns.items():
        for pattern in pattern_list:
            match = re.search(pattern, text_content, re.IGNORECASE | re.MULTILINE)
            if match:
                val = match.group(1).strip()
                # Simple cleaning
                if len(val) > 2: # Ignore noise
                     data[key] = val
                     break # Stop after first match for this key
    
    # Heuristic for Title if not found explicitly
    # Usually the first block of text or "Name of Work"
    work_match = re.search(r"Name of Work\s*[:\-\s]+(.*?)(?:\n|$)", text_content, re.IGNORECASE)
    if work_match:
        data["Title"] = work_match.group(1).strip()
    
    return data

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 parse_pdf.py <path_to_pdf>")
        sys.exit(1)
        
    pdf_path = sys.argv[1]
    print(f"--- Extracting: {pdf_path} ---")
    text = extract_text_from_pdf(pdf_path)
    print(text[:2000]) # Preview
    
    data = parse_pdf_content(text)
    print("\n--- Extracted Data ---")
    for k, v in data.items():
        print(f"{k}: {v}")
