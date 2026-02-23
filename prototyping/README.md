
# The "Smart Proxy" Prototype (Phase 1)

This folder documents the "Laptop-Scale" prototype for the Tender Intelligence Platform. The goal is to build a functional proof-of-concept on a local machine that validates the "Proxy Pattern" (downloading PDFs for instant access) without incurring cloud infrastructure costs. It serves as the immediate "Test Lab" for validating our assumptions before scaling.

**Goal:** Prove the "Proxy Pattern" locally on a laptop without server costs. Validating that downloading PDFs for "Instant Access" improves the user experience and enables basic text search.

## 1. Technical Architecture
*   **Infrastructure:** Local Machine (MacBook).
*   **Database:** SQLite + Local Folders.
*   **Storage:** Local Filesystem (`/downloads`).
*   **Scraper:** Enhanced Python script (`scrape_cppp.py` + `download_pdf.py`).

## 2. Core Features (The MVP Set)
1.  **Deep Scraping:** Visits Tender page -> Finds PDF -> Downloads to `downloads/`.
2.  **Instant Access:** Dashboard links open the *local copy*, guaranteeing speed and strictly avoiding "Session Expired" errors from government portals.
3.  **Basic Search:** Simple keyword search over titles (and potentially extracted PDF text if we add `pypdf`).

## 3. Cost Analysis
*   **Compute:** $0 (Local CPU).
*   **Storage:** $0 (Local HDD).
*   **External APIs:** None.

## 4. Next Steps
1.  Modify `scrape_cppp.py` to add a `download_pdf(url)` function.
2.  Store PDFs with a unique ID filename (`{TenderID}.pdf`).
3.  Update `app.py` to serve files from the `downloads/` directory.
