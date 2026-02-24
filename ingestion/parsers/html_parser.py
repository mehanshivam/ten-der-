from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

def parse_html(filepath):
    """
    Extracts structured text from a single HTML file using BeautifulSoup.
    Strips out javascript and css artifacts.
    """
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            soup = BeautifulSoup(f, 'html.parser')
            
            # Remove scripts and styles
            for script in soup(["script", "style"]):
                script.extract()
                
            text = soup.get_text(separator=' ')
            
            # Collapse spaces and blank lines
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            return '\n'.join(chunk for chunk in chunks if chunk)
            
    except Exception as e:
        logger.error(f"Error reading HTML {filepath}: {e}")
        return ""
