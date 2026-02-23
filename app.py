
from flask import Flask, render_template, redirect
import pandas as pd
import glob
import os
import subprocess
from datetime import datetime

app = Flask(__name__)

# Helper to find the latest CSV file
def get_latest_csv():
    # Look for files matching pattern
    list_of_files = glob.glob('*.csv') 
    if not list_of_files:
        return None
    return max(list_of_files, key=os.path.getctime)

@app.route('/')
def home():
    latest_file = get_latest_csv()
    
    tenders = []
    total = 0
    fresh = 0
    
    if latest_file:
        try:
            df = pd.read_csv(latest_file)
            # Fill NaN with empty string
            df = df.fillna('')
            tenders = df.to_dict(orient='records')
            total = len(tenders)
            # Just a mock stat
            fresh = total 
        except Exception as e:
            print(f"Error reading CSV: {e}")
            
    return render_template('index.html', tenders=tenders, total_tenders=total, fresh_today=fresh)

@app.route('/scrape')
def scrape():
    # Trigger the scraper script
    try:
        subprocess.run(['python3', 'scrape_cppp.py'], check=True)
    except Exception as e:
        return f"Error running scraper: {e}"
        
    return redirect('/')

if __name__ == '__main__':
    port = 5002  # Use 5002 to avoid conflicts
    print(f"Starting TenderScout on http://localhost:{port}")
    app.run(debug=True, port=port)
