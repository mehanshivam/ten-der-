
# Architecture: Laptop-Scale Prototype (The "Smart Proxy")

This document details the technical architecture for the local proof-of-concept. The primary goal is to validate the value of "Instant Access" (PDF Proxy) and "Deep Search" without incurring cloud costs.

## 1. High-Level Diagram

```mermaid
graph LR
    User[User (You)] -- Browser --> LocalApp[Flask Dashboard]
    LocalApp -- "1. Trigger" --> Scraper[Scraper Script]
    Scraper -- "2. HTTP Request" --> Govt[Govt Portals (CPPP)]
    Govt -- "3. HTML/PDF" --> Scraper
    Scraper -- "4. Save PDF" --> LocalFS[Local Filesystem /downloads]
    Scraper -- "5. Save Metadata" --> CSV[CSV / SQLite]
    LocalApp -- "6. Read" --> CSV
    LocalApp -- "7. Serve PDF" --> LocalFS
```

## 2. Component Breakdown

### A. Data Ingestion (The Scraper)
*   **Technology:** Python (`requests`, `beautifulsoup4`).
*   **Logic:**
    *   `scrape_cppp.py`: The entry point. Fetches the tender list.
    *   `downloader.py`: A new module responsible for fetching the actual PDF document. It handles:
        *   Session management (cookies).
        *   Retries for flaky connections.
        *   File naming conventions (`{TenderID}.pdf`).

### B. Data Storage (The Local Database)
*   **Metadata:** Simple **CSV** files (current state) or **SQLite** (if we need relational queries later).
    *   *Schema:* `TenderID`, `Title`, `ClosingDate`, `LocalFilePath`, `SourceURL`.
*   **Documents:** Raw PDF files stored in a `downloads/` folder within the project directory.

### C. The Application (The Interface)
*   **Technology:** **Flask** (Python Web Server).
*   **Functionality:**
    *   **Dashboard:** Renders the CSV data in an HTML table.
    *   **Proxy Endpoint:** A route `/download/<tender_id>` that serves the file from the local `downloads/` folder. This bypasses the original government URL, providing instant access.
    *   **Search:** Basic string matching (e.g., `if query in title`) implemented in Python.

## 3. Workflow (The "Happy Path")
1.  **User** clicks "Fetch Tenders" on the dashboard.
2.  **System** executes `python scrape_cppp.py`.
3.  **Scraper** gets the list of 10-20 active tenders.
4.  **Downloader** (New) iterates through the list, visits each detail page, and downloads the "Tender Notice" PDF.
5.  **Dashboard** reloads, showing a "View Local Copy" button instead of the external link.
6.  **User** clicks "View Local Copy" -> PDF opens instantly (0ms latency).

## 4. Current Limitations
*   **Blocking:** Running scraping and downloading synchronously will freeze the dashboard. (Solution: Run as background subprocess).
*   **Captchas:** Cannot handle "Search" captchas, only public lists.
*   **Scalability:** Storing thousands of PDFs will fill up the laptop disk eventually.
