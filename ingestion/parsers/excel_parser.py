import pandas as pd
import logging

logger = logging.getLogger(__name__)

def parse_excel(filepath):
    """
    Extracts structured tabular data from an Excel file (.xls, .xlsx).
    Handles potential multiple sheets by consolidating them.
    """
    text = ""
    try:
        # Read all sheets into a dictionary
        sheet_dict = pd.read_excel(filepath, sheet_name=None)
        
        for sheet_name, df in sheet_dict.items():
            text += f"\n--- SHEET: {sheet_name} ---\n"
            text += df.to_string(index=False) + "\n"
            
        return text
            
    except Exception as e:
        logger.error(f"Error reading Excel {filepath}: {e}")
        return ""
