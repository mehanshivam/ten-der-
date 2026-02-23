# How to Run the Prototype

This prototype implements the "Smart Proxy" architecture defined in `architecture.md`.

## Setup
Ensure dependencies are installed:
```bash
pip install -r requirements.txt
```

## Running the Components

### 1. Fetch Tender List (Scraper)
Run this script to fetch the latest tenders from CPPP and update the local database (`data/tenders.csv`).
```bash
python src/scraper.py
```

### 2. Download Documents (Downloader)
Run this script to download the placeholder documents for each tender.
```bash
python src/downloader.py
```
*Note: This currently creates placeholder PDFs based on the architecture. Real PDF download logic should be implemented here once the exact URL pattern is confirmed.*

### 3. Launch the Dashboard
Start the local Flask server to view the tenders and access the local copies.
```bash
python src/app.py
```
*Access*: Open http://localhost:5001 in your browser.
