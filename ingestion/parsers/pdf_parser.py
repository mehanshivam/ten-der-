import PyPDF2
import logging
from ingestion.ocr import run_ocr_on_pdf

logger = logging.getLogger(__name__)

def parse_pdf(filepath):
    """
    Extracts text from a single PDF file using PyPDF2.
    If the extracted text is suspiciously short (e.g. scanned image PDF),
    it dynamically routes to the OCR fallback engine.
    """
    text = ""
    try:
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
                    
        # OCR Fallback trigger
        if len(text.strip()) < 100:
            logger.info(f"[*] PDF text is very short (<100 chars). Retrying with OCR: {filepath}")
            ocr_text = run_ocr_on_pdf(filepath)
            if ocr_text:
                text = ocr_text
                
        return text
        
    except Exception as e:
        logger.error(f"Error reading PDF {filepath}: {e}")
        return ""
