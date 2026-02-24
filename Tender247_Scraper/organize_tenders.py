import os
import zipfile
import shutil

DOWNLOADS_DIR = "Tender247_Scraper/downloads"

def extract_zip(zip_path, extract_to):
    """
    Extracts a zip file to the specified directory.
    """
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
            print(f"Extracted: {zip_path} -> {extract_to}")
    except zipfile.BadZipFile:
        print(f"Error: Bad Zip File: {zip_path}")
    except Exception as e:
        print(f"Error extracting {zip_path}: {e}")

def organize_tenders():
    """
    Recursively scans the downloads directory for any zip files,
    extracts them into their own folders, and deletes the original zip
    to prevent re-extraction. Naturally handles nested zips.
    """
    if not os.path.exists(DOWNLOADS_DIR):
        print(f"Directory {DOWNLOADS_DIR} not found.")
        return

    extracted_any = True
    while extracted_any:
        extracted_any = False
        for root, dirs, files in os.walk(DOWNLOADS_DIR):
            for filename in files:
                if filename.lower().endswith(".zip"):
                    file_path = os.path.join(root, filename)
                    
                    # Create a directory name based on the zip file name (without extension)
                    folder_name = os.path.splitext(filename)[0]
                    extract_path = os.path.join(root, folder_name)
                    
                    if not os.path.exists(extract_path):
                        os.makedirs(extract_path)
                    
                    extract_zip(file_path, extract_path)
                    
                    # Delete the zip file so we don't process it again
                    try:
                        os.remove(file_path)
                        print(f"Deleted original zip: {file_path}")
                    except Exception as e:
                        print(f"Warning: Could not delete {file_path}: {e}")
                        # Rename it so it's not picked up again in the loop
                        try:
                            os.rename(file_path, file_path + ".processed")
                        except:
                            pass
                    
                    extracted_any = True
                    break # Break out of files loop
            
            if extracted_any:
                break # Break out of os.walk to restart from the top since the directory structure changed

if __name__ == "__main__":
    organize_tenders()
