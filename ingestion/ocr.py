import os
import logging

try:
    import pytesseract
    from PIL import Image
    import fitz  # PyMuPDF
except ImportError as e:
    logging.warning(f"[!] OCR dependencies missing. Scanned PDFs will fail: {e}")

logger = logging.getLogger(__name__)

def run_ocr_on_pdf(file_path):
    """
    Renders each page of a PDF as an image and uses Tesseract to extract text.
    Fallback for non-searchable or scanned PDFs.
    """
    if not os.path.exists(file_path):
        return ""

    logger.info(f"[*] Running OCR Fallback on: {file_path}")
    text_content = []
    
    try:
        # Open PDF with PyMuPDF
        pdf_document = fitz.open(file_path)
        
        for page_num in range(len(pdf_document)):
            page = pdf_document.load_page(page_num)
            
            # Render page to an image (PixMap)
            # High resolution zoom (2x) for better OCR
            zoom = 2
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            
            # Convert PyMuPDF PixMap to PIL Image
            if pix.colorspace and pix.colorspace.n == 4: # CMYK to RGB
                img = Image.frombytes("CMYK", [pix.width, pix.height], pix.samples).convert("RGB")
            else:
                mode = "RGBA" if pix.alpha else "RGB"
                img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)

            # Perform OCR on the image
            page_text = pytesseract.image_to_string(img)
            text_content.append(page_text)
            
        pdf_document.close()
        
    except Exception as e:
        logger.error(f"[!] OCR Failed for {file_path}: {e}")
        return ""
        
    return "\n".join(text_content)

def run_ocr_on_image(file_path):
    """
    Directly extracts text from standard image files (PNG/JPG).
    """
    try:
        img = Image.open(file_path)
        return pytesseract.image_to_string(img)
    except Exception as e:
        logger.error(f"[!] OCR Image Failed for {file_path}: {e}")
        return ""
