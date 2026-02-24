import logging
import os
from datetime import datetime

# Setup log directory
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

def setup_logger(name, log_file, level=logging.INFO):
    """
    Creates a dedicated logger that writes to both console and a specific file.
    """
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    file_handler = logging.FileHandler(os.path.join(LOG_DIR, log_file))
    file_handler.setFormatter(formatter)

    # Allow console output as well
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # Get the logger
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Prevent duplicate handlers if called multiple times
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger

# Pre-configured instances for the system
ingest_logger = setup_logger("Ingestion", "ingestion.log")
error_logger = setup_logger("ParsingErrors", "parsing_errors.log", level=logging.ERROR)
