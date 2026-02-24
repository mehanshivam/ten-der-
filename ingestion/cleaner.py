import re

def clean_extracted_text(raw_text):
    """
    Sanitizes chaotic text extracted from government PDFs and HTML.
    - Strips multiple spaces and newlines
    - Normalizes common currency symbols
    - Removes zero-width unicode characters
    """
    if not raw_text:
        return ""

    # 1. Remove weird unicode artifacts (zero-width spaces, BOMs, etc.)
    text = raw_text.replace('\u200b', '') \
                   .replace('\ufeff', '') \
                   .replace('\xa0', ' ')

    # 2. Normalize Currency
    text = text.replace("₹", "INR ") \
               .replace("Rs.", "INR ") \
               .replace("Rupees", "INR ")
               
    # 3. Collapse multiple spaces into a single space
    text = re.sub(r'[ \t]+', ' ', text)
    
    # 4. Collapse 3+ newlines into exactly two (to preserve paragraph breaks)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()
