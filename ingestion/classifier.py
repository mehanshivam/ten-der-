import os
import filetype
import mimetypes
import logging

logger = logging.getLogger(__name__)

def determine_file_type(file_path):
    """
    Uses filetype and mimetypes to determine the true MIME type of a file.
    Returns:
        mime_type (str): e.g., 'application/pdf', 'text/html'
        category (str): 'PRIMARY', 'BOQ', or 'ATTACHMENT'
    """
    if not os.path.exists(file_path):
        logger.error(f"[!] File not found for typing: {file_path}")
        return None, "UNKNOWN"

    try:
        # Get the actual MIME type, robust approach
        kind = filetype.guess(file_path)
        if kind is None:
            # Fallback for text files (HTML, XML, CSV, etc.) which don't have magic numbers
            true_mime, _ = mimetypes.guess_type(file_path)
            if not true_mime:
                true_mime = 'text/plain' # Ultimate safe fallback
        else:
            true_mime = kind.mime
        
        category = classify_by_mime(true_mime, file_path)
        return true_mime, category

    except Exception as e:
        logger.error(f"[!] Error classifying {file_path}: {e}")
        return None, "ERROR"

def classify_by_mime(mime_type, file_path):
    """
    Business logic to categorize a document.
    """
    filename = os.path.basename(file_path).lower()
    
    # 1. Primary Tender Documents
    if mime_type == 'application/pdf':
        # Many BOQs are accidentally PDFs, but we assume primary by default unless named as boq
        if 'boq' in filename:
            return "BOQ"
        return "PRIMARY"
        
    if mime_type in ['text/html', 'text/plain']:
        if 'boq' in filename:
             return "BOQ"
        return "PRIMARY"

    # 2. BOQ Files
    excel_mimes = [
        'application/vnd.ms-excel', 
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'application/CDFV2' # Old Excel format
    ]
    if mime_type in excel_mimes:
        return "BOQ"
        
    # XML sometimes represents structured BOQ data
    if mime_type in ['text/xml', 'application/xml']:
        if 'boq' in filename:
            return "BOQ"
        return "PRIMARY"

    # 3. Supporting Attachments / Images / Archives
    return "ATTACHMENT"

def sanitize_filename_extension(file_path, actual_mime_type):
    """
    Optional helper to rename files if their extension doesn't match their true MIME type.
    Useful for debugging issues where portals upload `.pdf` files that are actually `.jpg`.
    """
    pass # Implementation later if desired

if __name__ == "__main__":
    # Note: Requires `pip install python-magic` and `brew install libmagic`
    print("Classifier module ready.")
