from flask import Flask, render_template, send_file, request, redirect, url_for
import pandas as pd
import os
import subprocess
import threading

app = Flask(__name__)

# Config
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
CSV_PATH = os.path.join(DATA_DIR, 'tenders.csv')
DOWNLOAD_DIR = os.path.join(BASE_DIR, 'downloads')

@app.route('/')
def dashboard():
    tenders = []
    if os.path.exists(CSV_PATH):
        try:
            df = pd.read_csv(CSV_PATH)
            # Replace NaN with False/Empty string for template
            df = df.fillna('')
            tenders = df.to_dict('records')
        except Exception as e:
            print(f"Error reading CSV: {e}")
    
    return render_template('index.html', tenders=tenders)

@app.route('/download/<path:tender_id>')
def serve_pdf(tender_id):
    # Find file path from CSV or guess
    # Since filename logic is simple {SafeTenderID}.pdf, we try to reconstruct it
    # Ideally search the CSV for the real path
    # Decode the URL-encoded tender_id
    from urllib.parse import unquote
    tender_id = unquote(tender_id)
    
    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
        row = df[df['TenderID'] == tender_id]
        if not row.empty:
            local_path = row.iloc[0]['LocalPath']
            if local_path and not pd.isna(local_path) and os.path.exists(local_path):
                return send_file(local_path)
    
    
    # Fallback: Reconstruct the filename exactly how downloader.py makes it
    # downloader.py: filename = f"{tender_id.replace('/', '_')}.pdf"
    safe_name = tender_id.replace('/', '_') + '.pdf'
    path = os.path.join(DOWNLOAD_DIR, safe_name)
    
    if os.path.exists(path):
        return send_file(path)
        
    return f"File not found: {tender_id} <br> Looking for: {safe_name} <br> In: {DOWNLOAD_DIR}", 404

@app.route('/trigger-scrape', methods=['POST'])
def trigger_scrape():
    # Run in background to not block UI
    # For prototype, we just run the script
    script_path = os.path.join(os.path.dirname(__file__), 'scraper.py')
    subprocess.Popen(['python3', script_path])
    return redirect(url_for('dashboard'))

@app.route('/trigger-download', methods=['POST'])
def trigger_download():
    script_path = os.path.join(os.path.dirname(__file__), 'downloader.py')
    subprocess.Popen(['python3', script_path])
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    port = 5001 # 5001 to avoid conflict with standard 5000 if used
    print(f"Starting Prototype Dashboard on http://localhost:{port}")
    app.run(debug=True, port=port)
