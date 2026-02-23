import re
from bs4 import BeautifulSoup

file_path = "Tender247_Scraper/downloads/Tender_3_97627313/195360956.html"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

soup = BeautifulSoup(content, "html.parser")
text_content = soup.get_text(separator="\n")

print("--- TEXT CONTENT START ---")
print(text_content[:2000]) # Print first 2000 chars
print("--- TEXT CONTENT END ---")

gem_patterns = {
    "Bid End Date": r"(?:Bid End Date/Time|Bid End Date)\s*[:\-\n]+\s*(\d{2}-\d{2}-\d{4}\s\d{2}:\d{2}:\d{2})",
    "Organisation Name": r"Organisation Name\s*[:\-\n]+\s*(.*?)(?:\n|$)"
}

print("\n--- REGEX MATCHING ---")
for key, pattern in gem_patterns.items():
    match = re.search(pattern, text_content, re.IGNORECASE | re.MULTILINE)
    if match:
        print(f"MATCH {key}: '{match.group(1)}'")
    else:
        print(f"NO MATCH {key}")
