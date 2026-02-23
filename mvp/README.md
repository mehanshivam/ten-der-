
# Tender Intelligence Platform (The MVP)

This document outlines the architectural blueprint, cost structure, and revenue model for the full-scale "Cloud-Native" SaaS platform. It transforms the local prototype into a production-grade system capable of processing 5,000+ daily tenders, providing "Deep Search" vector capabilities, and competing directly with major aggregators like Tender247 at a fraction of the cost.

**Goal:** Build a scalable, cloud-native SaaS that aggregates tenders from 50+ government sources, enriches them with AI, and provides a "Google-like" search experience for contractors.

## 1. Value Proposition
*   **"Deep Search":** Finds opportunities hidden inside PDF documents (e.g., "CCTV" mentioned in a "Hospital Renovation" tender).
*   **Instant Access:** Reliable, fast downloads of tender documents (no broken government links).
*   **AI Summary:** Generates 3-bullet executive summaries of complex 50-page documents.

## 2. Technical Architecture (Cloud Native)
*   **Ingestion:** Python Scrapers on VPS Fleet (Rotating Proxies).
*   **Storage:** AWS S3 / Wasabi (Object Storage for millions of PDFs).
*   **Intelligence:** 
    *   **OCR:** Tesseract (Self-hosted) or Google Vision (Cloud w/ fallback).
    *   **Vectorization:** Local Embeddings (e.g., `all-MiniLM-L6-v2`) or OpenAI APIs.
    *   **Vector DB:** Pinecone / Pgvector for semantic search.
*   **Frontend:** React/Next.js Dashboard.

## 3. Cost Breakdown (Monthly Estimates for ~150k Tenders/Month)

| Component | Strategy: Bootstrap (Lean) | Strategy: Scale (Managed) |
| :--- | :--- | :--- |
| **Scraping Compute** | **$40** (Hetzner VPS) | **$200** (AWS EC2 Fleet) |
| **Proxies (Residential)** | **$100** (SmartProxy) | **$300+** (Bright Data) |
| **Storage (PDFs)** | **$6** (Wasabi - 1TB) | **$25** (S3 Standard) |
| **OCR & Processing** | **$50** (Self-hosted GPU) | **$1,000+** (Google Vision API) |
| **Vector Database** | **$0** (Self-hosted Pgvector) | **$70** (Pinecone Standard) |
| **App Hosting** | **$20** (Render/Vercel) | **$100** (Vercel Pro + DB) |
| **TOTAL BURN** | **~$216 / month** | **~$1,700+ / month** |

## 4. Revenue Model
*   **Subscription:** ₹5,000/month ($60/mo).
*   **Break-even Point (Bootstrap):** ~4 Customers.
*   **Data API:** Selling the clean JSON feed to *other* aggregators (Enterprise tier).
