import xml.etree.ElementTree as ET
import logging

logger = logging.getLogger(__name__)

def parse_xml(filepath):
    """
    Extracts text nodes from an XML file, ignoring tags and attributes.
    Useful for CPPP structural metadata exports.
    """
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
        
        text_elements = []
        for elem in root.iter():
            if elem.text and elem.text.strip():
                text_elements.append(elem.text.strip())
                
        return "\n".join(text_elements)
            
    except Exception as e:
        logger.error(f"Error reading XML {filepath}: {e}")
        return ""
