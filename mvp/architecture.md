
# Architecture: Cloud-Native MVP (The "Tender Intelligence Platform")

This document details the production-grade architecture for the SaaS platform. It is designed for **Scalability** (millions of documents), **Reliability** (99.9% uptime), and **Intelligence** (Vector Search).

## 1. High-Level Cloud Diagram

```mermaid
graph TD
    User([Subscriber]) -- HTTPS --> CDN[Cloudflare CDN]
    CDN --> FE[Next.js Dashboard]
    FE -- API --> BE[API Server (Python/FastAPI)]
    
    subgraph "Ingestion Pipeline (Async)"
        Orchestrator[Celery / Airflow] -- "Schedule" --> Queue[Redis Queue]
        Queue --> Worker1[Scraper Worker]
        Queue --> Worker2[Scraper Worker]
        Worker1 -- "Residential Proxy" --> Govt[Portal A]
        Worker2 -- "Residential Proxy" --> Govt2[Portal B]
    end

    subgraph "Processing & Storage"
        Worker1 -- "Raw PDF" --> S3[Object Storage (Wasabi/S3)]
        Worker1 -- "Metadata" --> DB[(Postgres DB)]
        
        S3 -- "Trigger" --> OCR[OCR Service (Tesseract)]
        OCR -- "Text" --> Embed[Embedding Model (Local/OpenAI)]
        Embed -- "Vectors" --> VectorDB[(Pgvector / Pinecone)]
    end

    BE -- "Query" --> VectorDB
    BE -- "Read" --> DB
```

## 2. Component Breakdown

### A. Ingestion Layer (The Fleet)
*   **Infrastructure:** Distributed Workers (e.g., AWS ECS or DigitalOcean Droplets).
*   **Job Queue (Redis):** Decouples scraping from scheduling.
    *   *Queue `scrape_tasks`:* "Visit CPPP List", "Visit GeM List".
    *   *Queue `download_tasks`:* "Download PDF for Tender X".
*   **Proxy Management:** Middleware to rotate IP addresses to prevent blocking.

### B. Storage Layer (The Data Lake)
*   **Relational DB (PostgreSQL):** Stores structured metadata (Dates, Values, Organization, Status).
    *   *Why Postgres?* Reliable, supports complex filtering, and supports Vector search via `pgvector` extension (Cost saving).
*   **Object Storage (Wasabi/S3):** Stores the raw PDF files.
    *   *Path Structure:* `/tenders/{year}/{month}/{source}/{tender_id}.pdf`
    *   *Cost Strategy:* Use Wasabi ($6/TB) instead of AWS S3 ($23/TB) to save 75%.

### C. Intelligence Layer (The "Magic")
*   **OCR Engine:** A dedicated heavy-compute worker (GPU preferred).
    *   *Stack:* Python + `Tesseract` (or `PaddleOCR` for better tables).
    *   *Task:* Converts scanned PDFs into searchable text strings.
*   **Vector Engine:**
    *   *Model:* `text-embedding-3-small` (OpenAI - Cheap) or `all-MiniLM-L6-v2` (Local - Free).
    *   *Function:* Converts text chunks into 1536-dimensional vectors.
    *   *Index:* `pgvector` index on the Postgres database for "Semantic Search".

### D. API & Frontend (The Product)
*   **API:** Python **FastAPI**. fast, async, and great for data apps.
*   **Frontend:** **Next.js** (React). Excellent SEO (for public pages) and snappy dashboard performance.
*   **Auth:** **Clerk** or **Supabase Auth** (Handles logins, emails, password resets out of the box).

## 3. Data Flow (The Pipeline)
1.  **Discovery:** Cron job adds "Check CPPP" task to Redis every 6 hours.
2.  **Scraping:** Worker grabs task, fetches list, identifies new Tender IDs.
3.  **Download:** Worker downloads PDF, uploads to S3, saves URL to Postgres.
4.  **Enrichment:**
    *   **Text Extraction:** OCR worker pulls PDF, extracts text.
    *   **Vectorization:** Text is chunked and embedded.
    *   **Indexing:** Vectors are stored in Postgres.
    *   **LLM Summary:** (Optional Premium Feature) Text is sent to LLM to generate "Executive Summary".
5.  **Consumption:** User searches "CCTV Hospital". API queries Vector DB. Returns highly relevant matches even if the title doesn't say "CCTV".

## 4. Key Differentiators vs. Prototype
| Feature | Prototype (Laptop) | MVP (Cloud) |
| :--- | :--- | :--- |
| **Concurrency** | Single-threaded | Massively Parallel |
| **Search** | Keyword Match | Semantic / Vector Match |
| **Reliability** | Manual / Flaky | 99.9% Uptime |
| **Storage** | Local Disk | Infinite Object Storage |
