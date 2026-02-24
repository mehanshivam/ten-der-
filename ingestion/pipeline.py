import os
from ingestion.classifier import determine_file_type
from ingestion.parsers.pdf_parser import parse_pdf
from ingestion.parsers.html_parser import parse_html
from ingestion.parsers.excel_parser import parse_excel
from ingestion.parsers.xml_parser import parse_xml
from ingestion.cleaner import clean_extracted_text
from utils.logger import ingest_logger, error_logger

def route_and_parse_file(file_path):
    """
    Given a raw file path, determines true MIME type,
    routes to correct parser, and returns the sanitized text.
    """
    mime_type, category = determine_file_type(file_path)
    
    # In Phase 5 MVP, we only care about extracting PRIMARY and sometimes BOQ text 
    if category == "ATTACHMENT":
        ingest_logger.debug(f"[Skip] Ignoring attachment: {file_path}")
        return ""
        
    raw_text = ""
    try:
        # Route to Parser based on true MIME Type
        if mime_type == 'application/pdf':
            raw_text = parse_pdf(file_path)
            
        elif mime_type == 'text/html':
            raw_text = parse_html(file_path)
            
        elif mime_type in ['application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/CDFV2']:
            raw_text = parse_excel(file_path)
            
        elif mime_type in ['text/xml', 'application/xml']:
            raw_text = parse_xml(file_path)
            
        elif mime_type == 'text/plain':
            with open(file_path, 'r', errors='ignore') as f:
                raw_text = f.read()
        else:
            error_logger.warning(f"No parser available for MIME type '{mime_type}': {file_path}")
            return ""

        # Step 5: Cleaner Layer
        clean_text = clean_extracted_text(raw_text)
        ingest_logger.info(f"[+] Successfully extracted {len(clean_text)} chars from {file_path}")
        return clean_text
        
    except Exception as e:
        error_logger.error(f"[!] Critical parsing failure on {file_path}. Error: {e}")
        return ""
        
def process_tender_directory(tender_dir_path):
    """
    Crawls an unpacked tender directory, processes all primary texts,
    and returns a monolithic clean representation of the entire tender.
    """
    combined_text = []
    
    # Prevent crash on missing directories
    if not os.path.exists(tender_dir_path):
        error_logger.error(f"[!] Directory not found: {tender_dir_path}")
        return ""
        
    for root, dirs, files in os.walk(tender_dir_path):
        for file in files:
            file_path = os.path.join(root, file)
            # Skip hidden files
            if file.startswith('.'):
                 continue
                 
            text = route_and_parse_file(file_path)
            if text:
                combined_text.append(f"--- SOURCE: {file} ---\n{text}")
                
    return "\n\n".join(combined_text)
