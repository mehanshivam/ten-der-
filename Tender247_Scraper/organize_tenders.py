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
    Iterates through zip files in the downloads directory,
    extracts them into their own folders, and handles nested zips.
    """
    # ensure downloads dir exists
    if not os.path.exists(DOWNLOADS_DIR):
        print(f"Directory {DOWNLOADS_DIR} not found.")
        return

    # iterate through all files in downloads dir
    for filename in os.listdir(DOWNLOADS_DIR):
        if filename.endswith(".zip"):
            file_path = os.path.join(DOWNLOADS_DIR, filename)
            
            # create a directory name based on the zip file name (without extension)
            folder_name = os.path.splitext(filename)[0]
            extract_path = os.path.join(DOWNLOADS_DIR, folder_name)
            
            # create the directory if it doesn't exist
            if not os.path.exists(extract_path):
                os.makedirs(extract_path)
            
            # extract the main zip file
            extract_zip(file_path, extract_path)
            
            # Check for nested zip files within the extracted folder
            for root, dirs, files in os.walk(extract_path):
                for nested_file in files:
                    if nested_file.endswith(".zip"):
                        nested_zip_path = os.path.join(root, nested_file)
                        
                        # create a folder for the nested zip
                        nested_folder_name = os.path.splitext(nested_file)[0]
                        nested_extract_path = os.path.join(root, nested_folder_name)
                        
                        if not os.path.exists(nested_extract_path):
                            os.makedirs(nested_extract_path)
                            
                        # extract nested zip
                        extract_zip(nested_zip_path, nested_extract_path)
                        
                        # Optional: Remove the nested zip file after extraction to save space? 
                        # For now, let's keep it to be safe, or we can move it.
                        # os.remove(nested_zip_path) 

if __name__ == "__main__":
    organize_tenders()
