import os
import shutil
import zipfile
import logging

# Ensure logging is configured (placeholder until logger.py is built)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def safe_unzip(zip_path, extract_dir, max_depth=3, current_depth=0):
    """
    Safely unzips a file recursively up to a maximum depth.
    
    Args:
        zip_path (str): Path to the source zip file.
        extract_dir (str): Destination directory for the extracted contents.
        max_depth (int): Maximum allowed recursion depth to prevent infinite loops.
        current_depth (int): Current recursion depth.
    """
    if current_depth > max_depth:
        logger.warning(f"[!] Max recursion depth reached at {zip_path}. Stopping extraction.")
        return

    try:
        # Ensure extraction directory exists
        os.makedirs(extract_dir, exist_ok=True)
        
        logger.info(f"Unzipping [Depth {current_depth}]: {zip_path}")
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(extract_dir)

        # After successful extraction, check the extracted folder for more zips
        extracted_files = []
        for root, dirs, files in os.walk(extract_dir):
            for file in files:
                extracted_files.append(os.path.join(root, file))

        for file_path in extracted_files:
            if file_path.lower().endswith('.zip'):
                # Extract the nested zip into a folder with the same name as the zip
                nested_extract_dir = os.path.splitext(file_path)[0]
                safe_unzip(
                    file_path, 
                    nested_extract_dir, 
                    max_depth=max_depth, 
                    current_depth=current_depth + 1
                )
                
                # Delete the nested zip file after extracting to prevent clutter
                try:
                    os.remove(file_path)
                    logger.debug(f"Removed processed nested zip: {file_path}")
                except Exception as e:
                    logger.error(f"Failed to remove nested zip {file_path}: {e}")

    except zipfile.BadZipFile:
        logger.error(f"[!] Bad Zip File: {zip_path}")
    except Exception as e:
        logger.error(f"[!] Error unpacking {zip_path}: {e}")

def unpack_tender_archive(tender_zip_path, base_output_dir):
    """
    Given a master tender zip file, unpacks it completely into a specific tender folder.
    Returns the path to the folder containing the fully extracted contents.
    """
    # Create the isolated sandbox folder for this tender
    tender_name = os.path.splitext(os.path.basename(tender_zip_path))[0]
    final_extract_dir = os.path.join(base_output_dir, tender_name)
    
    # Safe recursive unzipping
    safe_unzip(tender_zip_path, final_extract_dir)
    
    return final_extract_dir

if __name__ == "__main__":
    # Quick Test Execution
    print("Unpacker module ready. Import 'unpack_tender_archive' to use.")
