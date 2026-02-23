import pandas as pd
import os

file_path = "Tender247_Scraper/downloads/2026-02-18/extracted/Tender_10_97605925/195288119.xls"

try:
    # Try reading as HTML first because sometimes "xls" files from these portals are actually HTML tables
    try:
        dfs = pd.read_html(file_path)
        print("Successfully read as HTML (common for these portals). Found table:")
        print(dfs[0].head())
    except Exception:
        # Fallback to actual Excel reading
        df = pd.read_excel(file_path)
        print("Read as standard Excel file:")
        print(df.head())
        
except Exception as e:
    print(f"Error reading XLS: {e}")
