import os
import json
import uuid
import PyPDF2
from bs4 import BeautifulSoup
import pandas as pd

def extract_text_from_pdf(filepath):
    """Extracts text from a single PDF file."""
    try:
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
    except Exception as e:
        print(f"Error reading PDF {filepath}: {e}")
        return ""

def extract_text_from_html(filepath):
    """Extracts text from a single HTML file."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            soup = BeautifulSoup(f, 'html.parser')
            for script in soup(["script", "style"]):
                script.extract()
            text = soup.get_text(separator=' ')
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            return '\n'.join(chunk for chunk in chunks if chunk)
    except Exception as e:
        print(f"Error reading HTML {filepath}: {e}")
        return ""

def extract_text_from_excel(filepath):
    """Extracts text from an Excel file."""
    try:
        df = pd.read_excel(filepath)
        return df.to_string()
    except Exception as e:
        print(f"Error reading Excel {filepath}: {e}")
        return ""

def extract_text_from_txt(filepath):
    """Reads a text file."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading TXT {filepath}: {e}")
        return ""

def extract_structured(file_path):
    """
    Given an absolute file path, extracts all containing textual data.
    Will route based on the extension automatically.
    Returns the string text.
    """
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    if ext == '.pdf':
        text = extract_text_from_pdf(file_path)
    elif ext in ['.html', '.htm']:
        text = extract_text_from_html(file_path)
    elif ext in ['.xlsx', '.xls']:
        text = extract_text_from_excel(file_path)
    elif ext == '.txt':
        text = extract_text_from_txt(file_path)
    
    return text
